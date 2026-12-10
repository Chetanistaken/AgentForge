
from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from agentforge.core.exceptions import ToolExecutionError
from agentforge.tools.base import ToolResult


@dataclass(frozen=True)
class RetryPolicy:
    """Controls retries for eligible tool execution failures."""

    max_attempts: int = 1
    delay_seconds: float = 0.0
    backoff_multiplier: float = 2.0

    def __post_init__(self) -> None:
        if self.max_attempts < 1:
            raise ValueError("max_attempts must be at least 1.")

        if self.delay_seconds < 0:
            raise ValueError("delay_seconds cannot be negative.")

        if self.backoff_multiplier < 1:
            raise ValueError("backoff_multiplier must be at least 1.")

    async def execute(
        self,
        operation: Callable[[], Awaitable[ToolResult]],
    ) -> ToolResult:
        """Run an operation with retries for execution errors.

        Permission, validation and approval errors are not retried.
        Unsuccessful ToolResult values are returned without retrying.
        """
        delay = self.delay_seconds

        for attempt in range(1, self.max_attempts + 1):
            try:
                return await operation()
            except (ToolExecutionError, TimeoutError):
                if attempt >= self.max_attempts:
                    raise

                if delay > 0:
                    await asyncio.sleep(delay)

                delay *= self.backoff_multiplier

        raise RuntimeError("Retry loop exited unexpectedly.")
