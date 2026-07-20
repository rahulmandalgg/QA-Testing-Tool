"""
Generic, config-driven: load-time budget check against every page listed
in a --site YAML config. Uses the browser's own Navigation Timing API
rather than wall-clock time around page.goto(), so results reflect actual
page performance, not test-runner overhead.
"""
import pytest
from playwright.sync_api import Page


def get_load_time_ms(page: Page) -> float:
    timing = page.evaluate(
        "() => { const [nav] = performance.getEntriesByType('navigation'); "
        "return nav ? nav.loadEventEnd - nav.startTime : null; }"
    )
    return timing


@pytest.mark.performance
def test_page_loads_within_budget(page: Page, site_path, site_config):
    page.goto(site_path, wait_until="load")
    load_time_ms = get_load_time_ms(page)
    budget = site_config["performance"]["max_load_time_ms"]

    assert load_time_ms is not None, "Navigation timing unavailable"
    assert load_time_ms < budget, (
        f"{site_path} took {load_time_ms:.0f}ms to load (budget: {budget}ms)"
    )
