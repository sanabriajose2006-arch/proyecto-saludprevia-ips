import httpx
from app.config import settings


def get_client() -> httpx.AsyncClient:
    timeout = httpx.Timeout(
        settings.http_timeout_seconds,
        connect=settings.http_connect_timeout_seconds,
    )
    return httpx.AsyncClient(timeout=timeout)
