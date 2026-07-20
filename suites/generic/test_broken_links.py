"""
Generic, config-driven: works against any site listed in a --site YAML
config. Flags any response >=400 while visiting each configured page.
"""
import pytest
from playwright.sync_api import Page


@pytest.mark.smoke
def test_no_broken_links_or_images(page: Page, site_config):
    broken = []

    def check_response(response):
        if response.status >= 400:
            broken.append((response.url, response.status))

    page.on("response", check_response)

    for path in site_config["pages"]:
        page.goto(path, wait_until="load")

    assert not broken, f"Found broken resources: {broken}"
