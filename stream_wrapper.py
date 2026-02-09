from fastapi import Request, Depends
from fastapi.responses import StreamingResponse
import asyncio
from typing import Callable, Awaitable
from sse_writer import SseWriter
from startup import get_sse_writer


class StreamEndpoint:
    """
    Class-based wrapper for creating SSE streaming endpoints.
    
    Usage:
        async def my_work(sse: SseWriter, request: Request):
            await sse.send("progress", {"step": 1})
        
        endpoint = StreamEndpoint(my_work)
        app.get("/stream")(endpoint)
    """
    
    def __init__(
        self, 
        handler: Callable[[SseWriter, Request], Awaitable[None]],
        sse_dependency: Callable = get_sse_writer
    ):
        """
        Initialize the stream endpoint.
        
        Args:
            handler: Async function that performs the work.
                     Should accept (sse: SseWriter, request: Request)
            sse_dependency: Dependency function that provides SseWriter (default: get_sse_writer)
        """
        self.handler = handler
        self.sse_dependency = sse_dependency
    
    async def __call__(self, request: Request, sse: SseWriter = Depends(get_sse_writer)):
        """Handle incoming SSE requests."""
        async def runner():
            try:
                await sse.send("status", {"msg": "connected"})
                await self.handler(sse, request)
                await sse.send("done", {"ok": True})
            except Exception as e:
                await sse.send("error", {"message": str(e)})
            finally:
                await sse.close()

        asyncio.create_task(runner())

        headers = {
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        }
        return StreamingResponse(
            sse.stream(request), 
            media_type="text/event-stream", 
            headers=headers
        )
