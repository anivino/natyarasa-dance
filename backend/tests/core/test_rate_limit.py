import sys
import threading

from backend.app.core.rate_limit import FailureLimiter


def make_limiter() -> tuple[FailureLimiter, list[float]]:
    now = [1000.0]
    return FailureLimiter(limit=5, window_seconds=900, clock=lambda: now[0]), now


def test_blocks_after_the_limit_until_the_window_passes() -> None:
    limiter, now = make_limiter()
    for _ in range(5):
        assert limiter.retry_after("parent@example.com") == 0
        limiter.fail("parent@example.com")

    assert limiter.retry_after("parent@example.com") == 900
    assert limiter.retry_after("someone-else@example.com") == 0

    now[0] += 899
    assert limiter.retry_after("parent@example.com") == 1
    now[0] += 1
    assert limiter.retry_after("parent@example.com") == 0


def test_clear_forgets_earlier_failures() -> None:
    limiter, _ = make_limiter()
    for _ in range(5):
        limiter.fail("parent@example.com")

    limiter.clear("parent@example.com")

    assert limiter.retry_after("parent@example.com") == 0


def test_forgets_keys_whose_failures_have_all_expired() -> None:
    # Guesses with ever-new email addresses must not pile up in memory forever.
    limiter, now = make_limiter()
    for n in range(100):
        limiter.fail(f"guess{n}@example.com")

    now[0] += 900
    limiter.fail("new@example.com")

    assert list(limiter._failures) == ["new@example.com"]


def test_concurrent_sign_in_failures_never_raise() -> None:
    # Sign-in handlers run in worker threads that share one limiter.
    limiter = FailureLimiter(limit=5, window_seconds=0)  # clean-up runs on every failure
    errors: list[BaseException] = []

    def fail_many(worker: int) -> None:
        try:
            for n in range(3000):
                limiter.fail(f"w{worker}-{n}@example.com")
                limiter.retry_after(f"w{worker}-{n}@example.com")
        except Exception as error:  # noqa: BLE001 - any error in a thread must fail the test
            errors.append(error)

    switch_interval = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)  # switch threads very often to expose races
    try:
        threads = [threading.Thread(target=fail_many, args=(i,)) for i in range(8)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
    finally:
        sys.setswitchinterval(switch_interval)

    assert errors == []
