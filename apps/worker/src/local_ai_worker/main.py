from __future__ import annotations

import os

from redis import Redis
from rq import Queue, Worker

LISTEN_QUEUES = ["default", "indexing", "analysis"]


def run_worker(redis_url: str = "redis://localhost:6379/0") -> None:
    connection = Redis.from_url(redis_url)
    queues = [Queue(name, connection=connection) for name in LISTEN_QUEUES]
    worker = Worker(queues, connection=connection)
    worker.work(with_scheduler=True)


if __name__ == "__main__":
    run_worker(redis_url=os.getenv("REDIS_URL", "redis://localhost:6379/0"))
