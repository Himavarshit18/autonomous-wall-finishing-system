import asyncio
from typing import Callable, List, Coroutine, Any


# Simple in-process async pub/sub using a queue per subscriber.
_sub_queues: List[asyncio.Queue] = []


def subscribe() -> asyncio.Queue:
    """Create a subscriber queue and return it. Consumer should await on queue.get()."""
    q: asyncio.Queue = asyncio.Queue()
    _sub_queues.append(q)
    return q


async def publish(message: dict) -> None:
    """Publish message to all subscribers asynchronously. Non-blocking for caller.

    This function will schedule put() on subscriber queues and return quickly.
    """
    # snapshot to avoid mutation races
    queues = list(_sub_queues)
    coros: List[Coroutine[Any, Any, None]] = []
    for q in queues:
        # create tasks to put message to each queue to avoid blocking
        coros.append(q.put(message))
    if coros:
        # run concurrently
        await asyncio.gather(*coros)
