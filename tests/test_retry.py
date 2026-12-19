
import pytest
import httpx

from app.core import retry as retry_module
from app.core.retry import retry_async, is_retryable


# Retry execution tests

@pytest.mark.asyncio
async def test_retry_success_without_retry():
    async def operation():
        return "success"

    result = await retry_async(operation)

    assert result == "success"


@pytest.mark.asyncio
async def test_retry_succeeds_after_failures(monkeypatch):
    attempts = 0
    delays = []

    async def operation():
        nonlocal attempts
        attempts += 1

        if attempts < 3:
            raise httpx.ConnectError("Temporary failure")

        return "success"

    async def fake_sleep(delay):
        delays.append(delay)

    monkeypatch.setattr(
        retry_module.asyncio,
        "sleep",
        fake_sleep,
    )

    result = await retry_async(
        operation,
        max_attempts=4,
        base_delay=2,
    )

    assert result == "success"
    assert attempts == 3
    assert delays == [2, 4]


@pytest.mark.asyncio
async def test_retry_exhausts_attempts(monkeypatch):
    attempts = 0

    async def operation():
        nonlocal attempts
        attempts += 1
        raise httpx.ConnectError("Temporary failure")

    async def fake_sleep(delay):
        pass

    monkeypatch.setattr(
        retry_module.asyncio,
        "sleep",
        fake_sleep,
    )

    with pytest.raises(
        httpx.ConnectError,
        match="Temporary failure",
    ):
        await retry_async(
            operation,
            max_attempts=3,
            base_delay=1,
        )

    assert attempts == 3


# Error classification tests

def make_http_error(status_code: int) -> httpx.HTTPStatusError:
    request = httpx.Request("GET", "https://example.com")
    response = httpx.Response(status_code, request=request)

    return httpx.HTTPStatusError(
        "HTTP error",
        request=request,
        response=response,
    )


def test_timeout_is_retryable():
    assert is_retryable(httpx.TimeoutException("Timeout"))


def test_connection_error_is_retryable():
    assert is_retryable(httpx.ConnectError("Connection failed"))


def test_temporary_http_error_is_retryable():
    assert is_retryable(make_http_error(503))


def test_rate_limit_is_retryable():
    assert is_retryable(make_http_error(429))


def test_not_found_is_not_retryable():
    assert not is_retryable(make_http_error(404))


def test_bad_request_is_not_retryable():
    assert not is_retryable(make_http_error(400))


def test_generic_error_is_not_retryable():
    assert not is_retryable(RuntimeError("Unexpected error"))
