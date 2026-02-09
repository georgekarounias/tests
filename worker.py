from fastapi import Request
import asyncio
from sse_writer import SseWriter


class Worker:
    """Worker class that handles async workflow with SSE progress updates."""
    
    def __init__(self, sse: SseWriter):
        self.sse = sse
    
    async def do_work(self, request: Request) -> None:
        """Your async workflow. It can emit progress at any nested depth."""
        await self.sse.send("status", {"step": "step1", "msg": "Preparing inputs"})
        await asyncio.sleep(0.5)

        await self.sse.send("status", {"step": "step2", "msg": "Calling external APIs"})
        # Example "work" loop
        for i in range(1, 6):
            # stop early if client left
            if await request.is_disconnected():
                return

            await asyncio.sleep(0.7)
            await self.sse.send("progress", {"completed": i, "total": 5})

        await self.sse.send("status", {"step": "step3", "msg": "Finalizing"})
        await asyncio.sleep(0.4)
