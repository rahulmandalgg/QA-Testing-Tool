"""
Generic, config-driven: title/H1 checks against every page listed in a
--site YAML config.
"""
import pytest
from playwright.sync_api import Page


@pytest.mark.seo
def test_page_has_title_and_reasonable_length(page: Page, site_path, site_config):
    page.goto(site_path)
    title = page.title()
    max_len = site_config["seo"]["max_title_length"]

    assert title.strip(), f"{site_path} has no <title>"
    assert len(title) <= max_len, (
        f"{site_path} title is {len(title)} chars (Google truncates ~60-70)"
    )


@pytest.mark.seo
def test_homepage_has_exactly_one_h1(page: Page):
    page.goto("/")
    h1_count = page.locator("h1").count()

    assert h1_count == 1, f"Expected exactly one <h1> on the homepage, found {h1_count}"
