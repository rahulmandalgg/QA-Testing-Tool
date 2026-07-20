"""
Generic, config-driven: real axe-core scan against every page listed in a
--site YAML config. Fails only on critical/serious issues so noise doesn't
drown out signal.
"""
import pytest
from playwright.sync_api import Page
from axe_playwright_python.sync_playwright import Axe

axe = Axe()


@pytest.mark.accessibility
def test_no_serious_accessibility_violations(page: Page, site_path, site_config):
    page.goto(site_path)
    results = axe.run(page)

    fail_on_impact = set(site_config["accessibility"]["fail_on_impact"])
    blocking = [v for v in results.response["violations"] if v["impact"] in fail_on_impact]

    assert not blocking, (
        f"{len(blocking)} critical/serious accessibility violation(s) on {site_path}:\n"
        + results.generate_report()
    )
