"""A tiny "slow" web server for testing bench.py with predictable numbers.

Run it with:
    uv run uvicorn slow_server:app --port 8001

GET /delay           -> waits a random 50-500 ms, then answers
GET /delay?ms=200    -> waits exactly 200 ms
GET /delay?fail=0.1  -> 10% of requests answer with HTTP 500
"""

import asyncio
import random

from fastapi import FastAPI, HTTPException

app = FastAPI()


@app.get("/delay")
async def delay(ms: int | None = None, fail: float = 0.0, id: int | None = None):
    wait_ms = ms if ms is not None else random.randint(50, 500)
    # asyncio.sleep (not time.sleep!) so the server can wait for many requests at once.
    await asyncio.sleep(wait_ms / 1000)
    if random.random() < fail:
        raise HTTPException(status_code=500, detail="simulated failure")
    return {"id": id, "waited_ms": wait_ms}
