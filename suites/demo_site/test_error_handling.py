"""
Client: demo_site
Real-world value: verifies the site returns proper HTTP status codes instead of
silently serving a 200 for broken pages (which breaks SEO and monitoring tools that
rely on status codes to detect outages).
"""
import pytest
from playwright.sync_api import Page

BASE_URL = "https://the-internet.herokuapp.com"


@pytest.mark.smoke
@pytest.mark.parametrize(
    "path, expected_status",
    [
        ("/status_codes/200", 200),
        ("/status_codes/404", 404),
        ("/status_codes/500", 500),
    ],
)
def test_status_codes_page_returns_expected_status(page: Page, path, expected_status):
    response = page.goto(f"{BASE_URL}{path}")
    assert response.status == expected_status, (
        f"{path} returned {response.status}, expected {expected_status}"
    )


@pytest.mark.smoke
def test_nonexistent_page_does_not_return_200(page: Page):
    response = page.goto(f"{BASE_URL}/this-page-does-not-exist-12345")
    assert response.status != 200, (
        "A nonexistent URL returned HTTP 200 — broken links will look healthy to monitoring"
    )
