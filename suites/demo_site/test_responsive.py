"""
Client: demo_site
Real-world value: catches the single most common "looks broken on my phone" complaint
horizontal overflow (forces sideways scrolling) usually means a fixed-width element
that wasn't made responsive.
"""
import pytest
from playwright.sync_api import Page

BASE_URL = "https://the-internet.herokuapp.com"
MOBILE_VIEWPORT = {"width": 375, "height": 667}  # iPhone SE-ish


@pytest.mark.performance
@pytest.mark.parametrize("path", ["/", "/login"])
def test_no_horizontal_overflow_on_mobile(page: Page, path):
    page.set_viewport_size(MOBILE_VIEWPORT)
    page.goto(f"{BASE_URL}{path}", wait_until="load")

    scroll_width = page.evaluate("document.documentElement.scrollWidth")
    client_width = page.evaluate("document.documentElement.clientWidth")

    assert scroll_width <= client_width + 1, (
        f"{path} overflows horizontally on a {MOBILE_VIEWPORT['width']}px viewport "
        f"(content width {scroll_width}px) — likely a non-responsive element"
    )
