from __future__ import annotations

import asyncio
from dataclasses import dataclass
from functools import lru_cache
from typing import Any, cast

import httpx
import yaml  # type: ignore[import-untyped]

from local_ai_se.core.config import settings
from local_ai_se.core.logging import logger


@dataclass(slots=True)
class ModelInfo:
    name: str
    size_gb: float
    capabilities: set[str]


@dataclass(slots=True)
class RouteDecision:
    model: str
    reason: str
    base_url: str


class ModelRouter:
    def __init__(self) -> None:
        self.config = self._load_config()
        self._active_base_url = settings.ollama_base_url.rstrip("/")

    def _load_config(self) -> dict[str, Any]:
        config_path = settings.root_dir / settings.models_config_path
        with config_path.open("r", encoding="utf-8") as handle:
            payload = yaml.safe_load(handle)
        if not isinstance(payload, dict):
            return {}
        return cast(dict[str, Any], payload)

    async def discover_models(self) -> list[ModelInfo]:
        payload: dict[str, Any] | None = None
        errors: list[str] = []
        timeout = httpx.Timeout(settings.ollama_timeout_seconds, connect=5.0)

        for base_url in self._candidate_base_urls():
            url = f"{base_url.rstrip('/')}/api/tags"
            try:
                async with httpx.AsyncClient(timeout=timeout) as client:
                    response = await client.get(url)
                    response.raise_for_status()
                    body = response.json()
            except httpx.HTTPError as exc:
                message = str(exc) or exc.__class__.__name__
                errors.append(f"{url} => {message}")
                continue

            if not isinstance(body, dict):
                errors.append(f"{url} => non-object response")
                continue

            payload = cast(dict[str, Any], body)
            self._active_base_url = base_url.rstrip("/")
            break

        if payload is None:
            detail = " | ".join(errors) if errors else "no endpoints attempted"
            raise RuntimeError(f"Ollama discovery failed across candidates: {detail}")

        hints_raw = self.config.get("capability_hints", {})
        hints = cast(dict[str, list[str]], hints_raw if isinstance(hints_raw, dict) else {})
        models: list[ModelInfo] = []
        for item in payload.get("models", []):
            name = item.get("name", "")
            size_gb = round(float(item.get("size", 0)) / (1024**3), 2)
            lname = name.lower()
            caps_raw = item.get("capabilities", [])
            caps_list = caps_raw if isinstance(caps_raw, list) else []
            native_caps = {str(cap).lower() for cap in caps_list if isinstance(cap, str)}
            derived_caps = {cap for cap, needles in hints.items() if any(n in lname for n in needles)}

            capabilities = set(native_caps)
            if "completion" in native_caps:
                capabilities |= derived_caps
                capabilities.add("general")
            if "embedding" in native_caps:
                capabilities.add("embedding")
            if "vision" in native_caps:
                capabilities.add("vision")

            if not capabilities:
                capabilities = {"general"}

            models.append(ModelInfo(name=name, size_gb=size_gb, capabilities=capabilities))
        return models

    @property
    def active_base_url(self) -> str:
        return self._active_base_url

    def _candidate_base_urls(self) -> list[str]:
        configured = settings.ollama_base_url.rstrip("/")
        from_config_raw = self.config.get("fallback_base_urls", [])
        from_config = from_config_raw if isinstance(from_config_raw, list) else []
        fallback_from_config = [entry.rstrip("/") for entry in from_config if isinstance(entry, str)]
        defaults = [
            "http://host.docker.internal:11435",
            "http://172.17.0.1:11435",
            "http://host.docker.internal:11434",
            "http://172.17.0.1:11434",
        ]

        candidates = [configured, *fallback_from_config, *defaults]
        output: list[str] = []
        seen: set[str] = set()
        for base_url in candidates:
            if base_url and base_url not in seen:
                seen.add(base_url)
                output.append(base_url)
        return output

    async def route(self, task_type: str) -> RouteDecision:
        profiles_raw = self.config.get("profiles", {})
        profiles = cast(dict[str, Any], profiles_raw if isinstance(profiles_raw, dict) else {})
        normalized = task_type if task_type in profiles else "chat"
        profile_raw = profiles.get(normalized, {})
        profile = cast(dict[str, Any], profile_raw if isinstance(profile_raw, dict) else {})
        preferred_caps_raw = profile.get("preferred_caps", ["general"])
        preferred_caps = (
            [str(item) for item in preferred_caps_raw if isinstance(item, str)]
            if isinstance(preferred_caps_raw, list)
            else ["general"]
        )
        max_size_raw = profile.get("max_size_gb", 6.0)
        try:
            max_size = float(max_size_raw)
        except (TypeError, ValueError):
            max_size = 6.0
        gpu_memory_gb = await self._gpu_memory_gb()
        if gpu_memory_gb is None:
            max_size = min(max_size, 4.0)
        else:
            max_size = min(max_size, max(2.0, gpu_memory_gb - 1.0))

        candidates = await self.discover_models()
        if not candidates:
            raise RuntimeError("No local Ollama models discovered")
        eligible = [model for model in candidates if self._is_eligible(model, normalized)]
        if not eligible:
            raise RuntimeError(f"No eligible Ollama models for task '{normalized}'")

        ranked: list[tuple[int, float, ModelInfo]] = []
        for model in eligible:
            cap_score = sum(3 for cap in preferred_caps if cap in model.capabilities)
            size_penalty = abs(max_size - model.size_gb)
            ranked.append((cap_score, -size_penalty, model))

        ranked.sort(key=lambda item: (item[0], item[1]), reverse=True)
        winner = ranked[0][2]
        reason = (
            f"task={normalized} caps={sorted(winner.capabilities)} size_gb={winner.size_gb}"
            f" max_size={max_size} gpu_memory_gb={gpu_memory_gb}"
            f" base_url={self.active_base_url}"
        )
        logger.info("model_routed", model=winner.name, reason=reason, base_url=self.active_base_url)
        return RouteDecision(model=winner.name, reason=reason, base_url=self.active_base_url)

    @staticmethod
    def _is_eligible(model: ModelInfo, task_type: str) -> bool:
        if task_type == "embedding":
            return "embedding" in model.capabilities
        if task_type == "ocr":
            return "completion" in model.capabilities and (
                "vision" in model.capabilities or "ocr" in model.capabilities
            )
        return "completion" in model.capabilities

    async def _gpu_memory_gb(self) -> float | None:
        try:
            proc = await asyncio.create_subprocess_exec(
                "nvidia-smi",
                "--query-gpu=memory.total",
                "--format=csv,noheader,nounits",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
        except FileNotFoundError:
            return None
        stdout, _ = await proc.communicate()
        if proc.returncode != 0:
            return None
        line = stdout.decode("utf-8", errors="replace").splitlines()[0].strip()
        if not line:
            return None
        return round(float(line) / 1024.0, 2)


@lru_cache(maxsize=1)
def get_model_router() -> ModelRouter:
    return ModelRouter()
