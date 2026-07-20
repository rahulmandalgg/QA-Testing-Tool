"""
Client: demo_site
Real-world value: missing/duplicate titles and meta descriptions are a common,
easy-to-fix cause of poor Google ranking and bad link-preview cards on social media.
"""
import pytest
from playwright.sync_api import Page

BASE_URL = "https://the-internet.herokuapp.com"


@pytest.mark.seo
@pytest.mark.parametrize("path", ["/", "/login"])
def test_page_has_title_and_reasonable_length(page: Page, path):
    page.goto(f"{BASE_URL}{path}")
    title = page.title()

    assert title.strip(), f"{path} has no <title>"
    assert len(title) <= 70, f"{path} title is {len(title)} chars (Google truncates ~60-70)"


@pytest.mark.seo
def test_homepage_has_exactly_one_h1(page: Page):
    page.goto(BASE_URL)
    h1_count = page.locator("h1").count()

    assert h1_count == 1, f"Expected exactly one <h1> on the homepage, found {h1_count}"
