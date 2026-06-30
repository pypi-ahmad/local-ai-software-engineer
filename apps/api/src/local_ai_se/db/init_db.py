from __future__ import annotations

import asyncio

from local_ai_se.db import models  # noqa: F401
from local_ai_se.db.base import Base
from local_ai_se.db.session import engine


async def init_db() -> None:
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


if __name__ == "__main__":
    asyncio.run(init_db())
