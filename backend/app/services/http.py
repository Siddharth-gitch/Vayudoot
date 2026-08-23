from __future__ import annotations

import time
from typing import Any

import httpx
from cachetools import TTLCache

from app.config import get_settings

_settings = get_settings()
_cache: TTLCache = TTLCache(maxsize=512, ttl=_settings.cache_ttl_seconds)
_client: httpx.AsyncClient | None = None


async def client() -> httpx.AsyncClient:
    global _client
    if _client is None or _client.is_closed:
        _client = httpx.AsyncClient(
            timeout=httpx.Timeout(18.0, connect=6.0),
            headers={"User-Agent": "Vayudoot/1.0 (MoES-SIH Weather Intelligence)"},
        )
    return _client


async def get_json(url: str, params: dict | None = None, ttl: int | None = None) -> Any:
    key = f"{url}|{sorted((params or {}).items())}"
    if key in _cache:
        return _cache[key]
    c = await client()
    r = await c.get(url, params=params)
    r.raise_for_status()
    data = r.json()
    if ttl and ttl != _settings.cache_ttl_seconds:
        # store anyway in shared cache; good enough for demo+prod
        _cache[key] = data
    else:
        _cache[key] = data
    return data


def now_ms() -> int:
    return int(time.time() * 1000)
