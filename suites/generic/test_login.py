"""
Generic, config-driven: login flow using selectors from the --site YAML
config's "login" section. Skipped automatically if that section is absent
(no login form, or selectors haven't been collected yet).
"""
import pytest
from playwright.sync_api import Page, expect


@pytest.fixture
def login_config(site_config):
    login = site_config.get("login")
    if not login:
        pytest.skip("No 'login' section in the site config — nothing to test")
    return login


@pytest.mark.smoke
@pytest.mark.critical
def test_login_with_valid_credentials(page: Page, login_config):
    page.goto(login_config["path"])
    page.fill(login_config["username_selector"], login_config["valid_username"])
    page.fill(login_config["password_selector"], login_config["valid_password"])
    page.click(login_config["submit_selector"])

    expect(page.locator(login_config["success_indicator"])).to_be_visible()
    success_url_contains = login_config.get("success_url_contains")
    if success_url_contains:
        assert success_url_contains in page.url


@pytest.mark.smoke
@pytest.mark.critical
def test_login_with_invalid_credentials(page: Page, login_config):
    page.goto(login_config["path"])
    page.fill(login_config["username_selector"], login_config["invalid_username"])
    page.fill(login_config["password_selector"], login_config["invalid_password"])
    page.click(login_config["submit_selector"])

    expect(page.locator(login_config["error_indicator"])).to_be_visible()
