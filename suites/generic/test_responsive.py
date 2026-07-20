"""
Generic, config-driven: horizontal-overflow-on-mobile check against every
page listed in a --site YAML config. Horizontal overflow (forces sideways
scrolling) usually means a fixed-width element that wasn't made responsive.
"""
import pytest
from playwright.sync_api import Page


@pytest.mark.performance
def test_no_horizontal_overflow_on_mobile(page: Page, site_path, site_config):
    viewport = site_config["responsive"]["mobile_viewport"]
    page.set_viewport_size(viewport)
    page.goto(site_path, wait_until="load")

    scroll_width = page.evaluate("document.documentElement.scrollWidth")
    client_width = page.evaluate("document.documentElement.clientWidth")

    assert scroll_width <= client_width + 1, (
        f"{site_path} overflows horizontally on a {viewport['width']}px viewport "
        f"(content width {scroll_width}px) — likely a non-responsive element"
    )
