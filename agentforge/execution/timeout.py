
from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar

T = TypeVar("T")


class TimeoutHandler:
    """Runs asynchronous operations with a maximum execution duration."""

    def __init__(self, timeout_seconds: float = 30.0) -> None:
        if timeout_seconds <= 0:
            raise ValueError("Timeout must be greater than zero.")

        self.timeout_seconds = timeout_seconds

    async def run(
        self,
        operation: Callable[[], Awaitable[T]],
    ) -> T:
        """Execute an asynchronous operation with a timeout."""
        return await asyncio.wait_for(
            operation(),
            timeout=self.timeout_seconds,
        )
