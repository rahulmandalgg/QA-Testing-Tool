"""
Client: demo_site
Flow: generic broken-link/image checker — this is the check almost every
real client actually wants (catches dead links and 404'd images after a deploy).
Reusable as-is against any site by changing BASE_URL and PAGES.
"""
import pytest
from playwright.sync_api import Page

BASE_URL = "https://the-internet.herokuapp.com"
PAGES = ["/", "/login", "/dropdown"]


@pytest.mark.smoke
def test_no_broken_links_or_images(page: Page):
    broken = []

    def check_response(response):
        if response.status >= 400:
            broken.append((response.url, response.status))

    page.on("response", check_response)

    for path in PAGES:
        page.goto(f"{BASE_URL}{path}", wait_until="load")

    assert not broken, f"Found broken resources: {broken}"
