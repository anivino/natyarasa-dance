from collections.abc import Generator

import pytest

from backend.app.core.rate_limit import reset_login_limits


@pytest.fixture(autouse=True)
def fresh_login_limits() -> Generator[None, None, None]:
    # Failed sign-ins in one test must not lock out the next one.
    reset_login_limits()
    yield
