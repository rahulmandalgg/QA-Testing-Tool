"""
Generic, config-driven: verifies a nonexistent URL doesn't silently return
200 (which breaks SEO and monitoring tools that rely on status codes to
detect outages). Works against any site, no config needed beyond base_url.
"""
import pytest
from playwright.sync_api import Page


@pytest.mark.smoke
def test_nonexistent_page_does_not_return_200(page: Page):
    response = page.goto("/this-page-does-not-exist-12345")
    assert response.status != 200, (
        "A nonexistent URL returned HTTP 200 — broken links will look healthy to monitoring"
    )
