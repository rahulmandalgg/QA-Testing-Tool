import base64
import datetime
import re
import pytest
import yaml
from pathlib import Path
from urllib.parse import urlparse

REPORTS_DIR = Path(__file__).parent / "reports"
SCREENSHOTS_DIR = REPORTS_DIR / "screenshots"
DEFAULT_SITE_CONFIG = Path(__file__).parent / "sites" / "demo_site.yaml"

_SITE_CONFIG_DEFAULTS = {
    "pages": ["/"],
    "seo": {"max_title_length": 70},
    "performance": {"max_load_time_ms": 5000},
    "accessibility": {"fail_on_impact": ["critical", "serious"]},
    "responsive": {"mobile_viewport": {"width": 375, "height": 667}},
}


def pytest_addoption(parser):
    parser.addoption(
        "--site",
        action="store",
        default=str(DEFAULT_SITE_CONFIG),
        help="Path to a site YAML config (see sites/example.yaml). Drives "
        "base_url, pages, and optional login selectors for suites/generic.",
    )
    parser.addoption(
        "--pages",
        action="store",
        default=None,
        help="Comma-separated paths, overriding the 'pages' list from --site.",
    )


def _load_site_config(config):
    if hasattr(config, "_site_config"):
        return config._site_config

    site_arg = config.getoption("--site")
    base_url_override = config.getoption("base_url")
    ad_hoc = site_arg == str(DEFAULT_SITE_CONFIG) and base_url_override

    if ad_hoc:
        # --base-url given with no --site: don't silently inherit the demo
        # site's own page list, start from a blank slate instead.
        data = {}
    else:
        site_path = Path(site_arg)
        data = yaml.safe_load(site_path.read_text()) if site_path.exists() else {}

    config._site_source = "ad hoc (--base-url, no --site)" if ad_hoc else site_arg

    if base_url_override:
        data["base_url"] = base_url_override

    pages_override = config.getoption("--pages")
    if pages_override:
        data["pages"] = [p.strip() for p in pages_override.split(",") if p.strip()]

    for key, default in _SITE_CONFIG_DEFAULTS.items():
        if isinstance(default, dict):
            data[key] = {**default, **data.get(key, {})}
        else:
            data.setdefault(key, default)

    config._site_config = data
    return data


def pytest_generate_tests(metafunc):
    # Only suites/generic opt into this (via a "site_path" argument) so the
    # hardcoded suites/demo_site suite's own @pytest.mark.parametrize("path", ...)
    # calls are left alone.
    if "site_path" in metafunc.fixturenames:
        pages = _load_site_config(metafunc.config)["pages"]
        metafunc.parametrize("site_path", pages)


@pytest.fixture(scope="session")
def site_config(pytestconfig):
    return _load_site_config(pytestconfig)


@pytest.fixture(scope="session")
def base_url(site_config):
    """Overrides pytest-base-url's fixture so suites/generic's relative
    page.goto("/path") calls resolve against the --site config's base_url."""
    return site_config.get("base_url")


def _site_slug(site):
    name = site.get("name")
    if name:
        return re.sub(r"[^a-zA-Z0-9]+", "_", name).strip("_") or "site"
    netloc = urlparse(site.get("base_url", "")).netloc
    return re.sub(r"[^a-zA-Z0-9]+", "_", netloc).strip("_") or "site"


@pytest.hookimpl(hookwrapper=True)
def pytest_cmdline_main(config):
    # pytest_configure is a "historic" hook (no hookwrappers allowed there),
    # and pytest-html's own pytest_configure reads --html at normal priority
    # with no ordering guarantee relative to ours. pytest_cmdline_main runs
    # *before* pytest_configure is invoked at all, so redirecting --html here
    # reliably lands before pytest-html builds its Report object.
    explicit_html = any(
        a == "--html" or a.startswith("--html=") for a in config.invocation_params.args
    )
    if not explicit_html:
        site = _load_site_config(config)
        report_path = REPORTS_DIR / f"{_site_slug(site)}.html"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        config.option.htmlpath = str(report_path)

    yield


@pytest.hookimpl(trylast=True)
def pytest_configure(config):
    from pytest_metadata.plugin import metadata_key

    site = _load_site_config(config)
    metadata = config.stash[metadata_key]
    metadata["Site Under Test"] = site.get("base_url", "n/a")
    metadata["Site Config"] = config._site_source
    metadata["Run Started"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # drop noisy default rows that aren't useful to a client reading the report
    for key in ("JAVA_HOME", "Plugins", "Packages", "Base URL"):
        metadata.pop(key, None)


def pytest_html_report_title(report):
    report.title = "QA Test Report"


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    extra = getattr(report, "extra", [])

    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page is not None:
            SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
            screenshot_path = SCREENSHOTS_DIR / f"{item.name}.png"
            page.screenshot(path=str(screenshot_path))

            pytest_html = item.config.pluginmanager.getplugin("html")
            if pytest_html is not None:
                screenshot_b64 = base64.b64encode(screenshot_path.read_bytes()).decode()
                extra.append(pytest_html.extras.image(screenshot_b64, mime_type="image/png"))

    report.extra = extra
