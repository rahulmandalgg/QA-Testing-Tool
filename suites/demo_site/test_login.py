"""
Client: demo_site (public sandbox: https://the-internet.herokuapp.com)
Flow: login form — valid credentials, invalid credentials.
"""
import pytest
from playwright.sync_api import Page, expect

BASE_URL = "https://the-internet.herokuapp.com"


@pytest.mark.smoke
@pytest.mark.critical
def test_login_with_valid_credentials(page: Page):
    page.goto(f"{BASE_URL}/login")
    page.fill("#username", "tomsmith")
    page.fill("#password", "SuperSecretPassword!")
    page.click("button[type='submit']")

    expect(page.locator(".flash.success")).to_be_visible()
    expect(page).to_have_url(f"{BASE_URL}/secure")


@pytest.mark.smoke
@pytest.mark.critical
def test_login_with_invalid_credentials(page: Page):
    page.goto(f"{BASE_URL}/login")
    page.fill("#username", "wrong_user")
    page.fill("#password", "wrong_password")
    page.click("button[type='submit']")

    expect(page.locator(".flash.error")).to_be_visible()
    expect(page).to_have_url(f"{BASE_URL}/login")
