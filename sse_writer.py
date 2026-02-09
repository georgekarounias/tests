from fastapi import Request
import asyncio
import json
from typing import Any, AsyncIterator

class SseWriter:
    """
    A tiny helper that your async functions can use to push events.
    Internally it just enqueues bytes; the StreamingResponse generator yields them.
    """
    def __init__(self) -> None:
        self._q: asyncio.Queue[bytes] = asyncio.Queue()
        self._closed = False

    def sse_event(self, event: str, data: Any) -> bytes:
        """
        Build one SSE event frame.
        """
        return (
                f"event: {event}\n"
                f"data: {json.dumps(data, ensure_ascii=False)}\n\n"
            ).encode("utf-8")

    async def send(self, event: str, data: Any) -> None:
        if self._closed:
            return
        await self._q.put(self.sse_event(event, data))

    async def ping(self) -> None:
        # SSE comment line as heartbeat
        if self._closed:
            return
        await self._q.put(b": ping\n\n")

    async def close(self) -> None:
        self._closed = True
        # Sentinel to stop the stream
        await self._q.put(b"")

    async def stream(self, request: Request) -> AsyncIterator[bytes]:
        """
        Async generator used by StreamingResponse.
        Stops if client disconnects or close() is called.
        """
        while True:
            if await request.is_disconnected():
                break

            chunk = await self._q.get()
            if chunk == b"":
                break

            yield chunk
