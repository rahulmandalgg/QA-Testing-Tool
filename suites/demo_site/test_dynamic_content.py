"""
Client: demo_site
Flow: dynamically loaded content — a common source of flaky-test bugs
(the whole point of testing it is to prove our waits are correct, not timing-based).
"""
import pytest
from playwright.sync_api import Page, expect

BASE_URL = "https://the-internet.herokuapp.com"


@pytest.mark.smoke
def test_dynamic_loading_reveals_finish_text(page: Page):
    page.goto(f"{BASE_URL}/dynamic_loading/1")
    page.click("button")

    expect(page.locator("#finish")).to_be_hidden()
    expect(page.locator("#finish h4")).to_have_text("Hello World!", timeout=10_000)


@pytest.mark.smoke
def test_dropdown_options_are_selectable(page: Page):
    page.goto(f"{BASE_URL}/dropdown")
    page.select_option("#dropdown", "2")

    expect(page.locator("#dropdown")).to_have_value("2")
