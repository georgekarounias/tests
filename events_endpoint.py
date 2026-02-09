from fastapi import Request
from worker import Worker
from stream_wrapper import StreamEndpoint
from sse_writer import SseWriter


async def do_work_handler(sse: SseWriter, request: Request):
    """Work function for the events endpoint."""
    worker = Worker(sse)
    await worker.do_work(request)


# Create the endpoint using the wrapper
events = StreamEndpoint(do_work_handler)
