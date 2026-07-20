"""
Client: demo_site
Real-world value: ADA/WCAG accessibility lawsuits against small businesses have risen
sharply in recent years, and most site owners have never had their pages scanned.
This runs a real axe-core scan (the same engine Chrome DevTools/Lighthouse use) and
fails the build only on critical/serious issues, so noise doesn't drown out signal.
"""
import pytest
from playwright.sync_api import Page
from axe_playwright_python.sync_playwright import Axe

BASE_URL = "https://the-internet.herokuapp.com"
FAIL_ON_IMPACT = {"critical", "serious"}

axe = Axe()


@pytest.mark.accessibility
@pytest.mark.parametrize("path", ["/", "/login", "/dropdown"])
def test_no_serious_accessibility_violations(page: Page, path):
    page.goto(f"{BASE_URL}{path}")
    results = axe.run(page)

    blocking = [v for v in results.response["violations"] if v["impact"] in FAIL_ON_IMPACT]

    assert not blocking, (
        f"{len(blocking)} critical/serious accessibility violation(s) on {path}:\n"
        + results.generate_report()
    )
