import asyncio

from local_ai_se.model_router.service import ModelInfo, ModelRouter


class DummyRouter(ModelRouter):
    async def discover_models(self) -> list[ModelInfo]:
        return [
            ModelInfo(
                name="qwen3.5:4b",
                size_gb=3.4,
                capabilities={"completion", "code", "general", "reasoning"},
            ),
            ModelInfo(name="qwen3-embedding:4b", size_gb=2.5, capabilities={"embedding"}),
            ModelInfo(name="glm-ocr:latest", size_gb=2.2, capabilities={"completion", "ocr", "vision"}),
        ]


def test_route_embedding_prefers_embedding_model() -> None:
    router = DummyRouter()
    decision = asyncio.run(router.route("embedding"))
    assert decision.model == "qwen3-embedding:4b"


def test_route_code_prefers_code_capability() -> None:
    router = DummyRouter()
    decision = asyncio.run(router.route("code"))
    assert decision.model == "qwen3.5:4b"
