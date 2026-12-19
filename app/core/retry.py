
import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar
from app.core.logger import logger
import httpx

T = TypeVar("T")


def is_retryable(error: Exception) -> bool:
    if isinstance(error, httpx.TimeoutException):
        return True

    if isinstance(error, httpx.TransportError):
        return True

    if isinstance(error, httpx.HTTPStatusError):
        return error.response.status_code in {
            408,  # Request Timeout
            429,  # Too Many Requests
            500,  # Internal Server Error
            502,  # Bad Gateway
            503,  # Service Unavailable
            504,  # Gateway Timeout
        }

    return False


async def retry_async(
    operation: Callable[[], Awaitable[T]],
    max_attempts: int = 4,
    base_delay: float = 2,
) -> T:
    for attempt in range(max_attempts):
        try:
            return await operation()

        except Exception as error:
            if (
                attempt == max_attempts - 1
                or not is_retryable(error)
            ):
                raise

            delay = base_delay * (2 ** attempt)
            logger.warning(
                "Operation failed. Attempt %s/%s. Retrying in %s seconds. Error: %s",
                attempt + 1,
                max_attempts,
                delay,
                error,
            )
            await asyncio.sleep(delay)

    raise RuntimeError("Retry operation exhausted")
