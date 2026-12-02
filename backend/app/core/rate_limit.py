"""Limits on failed sign-in attempts.

shortcut: failures are counted in this process's memory, so they reset when the
backend restarts and are not shared between processes; move them to the database
if the backend ever runs more than one worker process.
"""

import math
import threading
import time
from collections import deque
from collections.abc import Callable

from fastapi import HTTPException, Request, status

WINDOW_SECONDS = 15 * 60


class FailureLimiter:
    def __init__(
        self,
        limit: int,
        window_seconds: int,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._limit = limit
        self._window_seconds = window_seconds
        self._clock = clock
        self._failures: dict[str, deque[float]] = {}
        self._next_sweep = clock() + window_seconds
        # Sign-in handlers run in worker threads that all share one limiter.
        self._lock = threading.Lock()

    def retry_after(self, key: str) -> int:
        """Seconds until `key` may try again; 0 when it is allowed now."""
        with self._lock:
            failures = self._failures.get(key)
            if not failures:
                return 0
            now = self._clock()
            while failures and failures[0] <= now - self._window_seconds:
                failures.popleft()
            if len(failures) < self._limit:
                return 0
            return math.ceil(failures[0] + self._window_seconds - now)

    def fail(self, key: str) -> None:
        with self._lock:
            now = self._clock()
            if now >= self._next_sweep:
                # Once per window, forget keys with no recent failures so memory stays bounded.
                cutoff = now - self._window_seconds
                for stale in [k for k, f in self._failures.items() if not f or f[-1] <= cutoff]:
                    del self._failures[stale]
                self._next_sweep = now + self._window_seconds
            self._failures.setdefault(key, deque()).append(now)

    def clear(self, key: str) -> None:
        with self._lock:
            self._failures.pop(key, None)

    def reset(self) -> None:
        with self._lock:
            self._failures.clear()


_by_email = FailureLimiter(limit=5, window_seconds=WINDOW_SECONDS)
_by_ip = FailureLimiter(limit=30, window_seconds=WINDOW_SECONDS)


def _keys(request: Request, email: str) -> list[tuple[FailureLimiter, str]]:
    keys = [(_by_email, email.strip().lower())]
    # Only Cloudflare's header names the real visitor. Without it every request seems
    # to come from the frontend container, and an IP limit would lock out everyone.
    visitor_ip = request.headers.get("cf-connecting-ip")
    if visitor_ip:
        keys.append((_by_ip, visitor_ip))
    return keys


def check_login_allowed(request: Request, email: str) -> None:
    wait = max(limiter.retry_after(key) for limiter, key in _keys(request, email))
    if wait:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={
                "error": {
                    "code": "TOO_MANY_ATTEMPTS",
                    "message": "Too many failed sign-in attempts. "
                    "Please wait a few minutes and try again.",
                }
            },
            headers={"Retry-After": str(wait)},
        )


def record_login_failure(request: Request, email: str) -> None:
    for limiter, key in _keys(request, email):
        limiter.fail(key)


def record_login_success(email: str) -> None:
    _by_email.clear(email.strip().lower())


def reset_login_limits() -> None:
    _by_email.reset()
    _by_ip.reset()
