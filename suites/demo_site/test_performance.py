"""
Client: demo_site
Real-world value: catches slow-loading pages before customers bounce off them.
Uses the browser's own Navigation Timing API rather than wall-clock time around
page.goto(), so results reflect actual page performance, not test-runner overhead.
"""
import pytest
from playwright.sync_api import Page

BASE_URL = "https://the-internet.herokuapp.com"
MAX_LOAD_TIME_MS = 5000


def get_load_time_ms(page: Page) -> float:
    timing = page.evaluate(
        "() => { const [nav] = performance.getEntriesByType('navigation'); "
        "return nav ? nav.loadEventEnd - nav.startTime : null; }"
    )
    return timing


@pytest.mark.performance
@pytest.mark.parametrize("path", ["/", "/login"])
def test_page_loads_within_budget(page: Page, path):
    page.goto(f"{BASE_URL}{path}", wait_until="load")
    load_time_ms = get_load_time_ms(page)

    assert load_time_ms is not None, "Navigation timing unavailable"
    assert load_time_ms < MAX_LOAD_TIME_MS, (
        f"{path} took {load_time_ms:.0f}ms to load "
        f"(budget: {MAX_LOAD_TIME_MS}ms)"
    )
