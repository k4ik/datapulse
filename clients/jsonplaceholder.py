import httpx
from typing import Any

class JSONPlaceholderClient:
    def __init__(self) -> None:
        self.client = httpx.AsyncClient(
            base_url="https://jsonplaceholder.typicode.com",
            headers={
                "Accept": "application/json",
                "User-Agent": "DataPulse/1.0",
            },
            timeout=httpx.Timeout(10.0, connect=5.0),
        )

    async def _request(
        self,
        method: str,
        endpoint: str,
        params: dict | None = None,
        json: dict | None = None,
    ) -> Any:
        response = await self.client.request(
            method,
            endpoint,
            params=params,
            json=json,
        )

        response.raise_for_status()

        return response.json()

    async def get_posts(
        self,
        params: dict | None = None,
    ) -> list[dict[str, Any]]:
        return await self._request(
            "GET",
            "/posts",
            params=params,
        )

    async def get_post(
        self,
        post_id: int,
    ) -> dict[str, Any]:
        return await self._request(
            "GET",
            f"/posts/{post_id}",
        )

    async def get_user(
        self,
        user_id: int,
    ) -> dict[str, Any]:
        return await self._request(
            "GET",
            f"/users/{user_id}",
        )

    async def create_post(
        self,
        title: str,
        body: str,
        user_id: int,
    ) -> dict[str, Any]:
        return await self._request(
            "POST",
            "/posts",
            json={
                "title": title,
                "body": body,
                "userId": user_id,
            },
        )

    async def aclose(self) -> None:
        await self.client.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        await self.aclose()
