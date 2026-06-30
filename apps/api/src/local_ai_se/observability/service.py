from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass


@dataclass(slots=True)
class RuntimeMetrics:
    cpu_load_1m: float
    memory_total_kb: int
    memory_available_kb: int
    gpu_snapshot: str | None


class MetricsService:
    async def collect(self) -> RuntimeMetrics:
        cpu_load = float((await asyncio.to_thread(self._read_loadavg))[0])
        mem_total, mem_available = await asyncio.to_thread(self._read_meminfo)
        gpu = await self._gpu_snapshot()
        return RuntimeMetrics(
            cpu_load_1m=cpu_load,
            memory_total_kb=mem_total,
            memory_available_kb=mem_available,
            gpu_snapshot=gpu,
        )

    @staticmethod
    def _read_loadavg() -> tuple[str, str, str]:
        fields = open("/proc/loadavg", encoding="utf-8").read().strip().split()
        return fields[0], fields[1], fields[2]

    @staticmethod
    def _read_meminfo() -> tuple[int, int]:
        total = 0
        available = 0
        with open("/proc/meminfo", encoding="utf-8") as handle:
            for line in handle:
                if line.startswith("MemTotal:"):
                    total = int(line.split()[1])
                if line.startswith("MemAvailable:"):
                    available = int(line.split()[1])
        return total, available

    async def _gpu_snapshot(self) -> str | None:
        try:
            proc = await asyncio.create_subprocess_exec(
                "nvidia-smi",
                "--query-gpu=name,memory.total,memory.used,utilization.gpu",
                "--format=csv,noheader",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
        except FileNotFoundError:
            return None
        stdout, _stderr = await proc.communicate()
        if proc.returncode != 0:
            return None
        return stdout.decode("utf-8", errors="replace").strip()

    @staticmethod
    def to_json(metrics: RuntimeMetrics) -> str:
        return json.dumps(metrics.__dict__, ensure_ascii=True)
