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
