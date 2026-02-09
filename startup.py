from fastapi import Depends
from sse_writer import SseWriter
from worker import Worker


def get_sse_writer() -> SseWriter:
    """Dependency that provides an SseWriter instance."""
    return SseWriter()


def get_worker(sse: SseWriter = Depends(get_sse_writer)) -> Worker:
    """Dependency that provides a Worker instance with injected SseWriter."""
    return Worker(sse)
