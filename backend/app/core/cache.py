"""轻量 TTL 缓存（进程内）。"""
import threading
import time
from functools import wraps
from typing import Any, Callable

_lock = threading.Lock()
_cache: dict[str, tuple[float, Any]] = {}


def get(key: str) -> Any | None:
    with _lock:
        item = _cache.get(key)
        if item is None:
            return None
        expire_at, value = item
        if time.time() > expire_at:
            _cache.pop(key, None)
            return None
        return value


def set(key: str, value: Any, ttl: int) -> None:
    with _lock:
        _cache[key] = (time.time() + ttl, value)


def ttl_cache(ttl: int):
    """装饰器：按 (函数名, args, kwargs) 缓存结果 ttl 秒。"""

    def decorator(fn: Callable):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            key = f"{fn.__module__}.{fn.__name__}:{args}:{sorted(kwargs.items())}"
            hit = get(key)
            if hit is not None:
                return hit
            value = fn(*args, **kwargs)
            if value is not None:
                set(key, value, ttl)
            return value

        return wrapper

    return decorator


def clear() -> None:
    with _lock:
        _cache.clear()
