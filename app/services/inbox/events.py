import asyncio
from collections import defaultdict
from typing import Any


class InboxEventBus:
    def __init__(self):
        self._subscribers: dict[int, asyncio.Queue] = {}
        self._next_id = 0

    def subscribe(self) -> tuple[int, asyncio.Queue]:
        self._next_id += 1
        queue: asyncio.Queue = asyncio.Queue()
        self._subscribers[self._next_id] = queue
        return self._next_id, queue

    def unsubscribe(self, subscriber_id: int) -> None:
        self._subscribers.pop(subscriber_id, None)

    def publish(self, event: dict[str, Any]) -> None:
        for queue in list(self._subscribers.values()):
            queue.put_nowait(event)


inbox_events = InboxEventBus()
