# QA Testing-as-a-Service

Automated end-to-end test suites that catch broken flows, dead links, and regressions
on a live website — run on a schedule, with an HTML report and failure screenshots.

## Why this exists

Small businesses and agencies rarely have any automated testing. Things silently break
after a deploy — a login form stops working, an image link 404s, a dropdown stops
responding — and nobody notices until a customer complains. This runs a test suite
against a client's site every day and reports what broke.

## Project structure

```
sites/<client_name>.yaml one YAML per client: base_url, pages, thresholds, optional login selectors
suites/generic/          dynamic, config-driven checks — point at any site via --site
suites/<client_name>/    hand-written suites for flows too specific to generalize (e.g. demo_site)
conftest.py              loads --site config, styled report + metadata, screenshots on failure
static/custom.css        report theme (cards, color-coded pass/fail badges, readable typography)
pytest.ini               config: runs everything in suites/, registers markers, drives the HTML report
.github/workflows/       scheduled CI run + manual trigger, uploads the report as an artifact
```

Each run writes its own `reports/<site_name>.html` (named from the YAML's `name`, or the
`--base-url` host for ad hoc runs) so testing multiple sites doesn't overwrite each other's
report. Pass `--html some/path.html` yourself to pick an exact filename instead.

## Testing any website (dynamic / config-driven)

`suites/generic/` isn't tied to any one site — it takes a `--site` YAML config and runs
broken-links, accessibility, SEO, performance, responsive, and (optionally) login checks
against whatever `base_url`/`pages` that file specifies.

```bash
cp sites/example.yaml sites/my_client.yaml   # edit base_url, pages, login selectors
python -m pytest suites/generic --site sites/my_client.yaml
```

- Delete the `login:` block in the YAML if the site has no login form, or you haven't
  collected selectors yet — that test is skipped automatically, everything else still runs.
- [sites/demo_site.yaml](sites/demo_site.yaml) reproduces the `demo_site` checks below through
  this config-driven path, so you can compare both approaches against the same site.

### Quick one-off, no YAML file

`--base-url` and `--pages` override the config directly — handy for a single ad hoc check
without creating a site file:

```bash
python -m pytest suites/generic --base-url https://example.com --pages "/,/about,/contact"
```

- Without `--pages`, only `/` is checked (it does **not** fall back to `demo_site.yaml`'s
  page list, so it won't 404 against paths like `/dropdown` that don't exist on your site).
- The login test skips automatically since there's no `login:` section to read selectors from.
- Thresholds (title length, load-time budget, a11y impact levels, mobile viewport) fall back
  to the same built-in defaults `sites/demo_site.yaml` uses. Use `--site` instead of
  `--base-url` if you need to change those.

This covers checks that don't need any knowledge of the site's markup. Flows like a
multi-step checkout or a quiz still need hand-written Playwright code — write those as a
new folder under `suites/<client_name>/`, same as `demo_site` below.

The `suites/demo_site/` folder is a working example built against a public test
sandbox (https://the-internet.herokuapp.com) — no client data required to run or
extend this project. It covers the checks that come up in almost every real
engagement:

| Suite | Marker | What it catches |
|---|---|---|
| `test_login.py` | `smoke`, `critical` | Core auth flow breaking |
| `test_dynamic_content.py` | `smoke` | Flaky waits / race conditions on dynamic UI |
| `test_broken_links.py` | `smoke` | Dead links/images after a deploy |
| `test_error_handling.py` | `smoke` | Pages silently returning 200 instead of proper error codes |
| `test_accessibility.py` | `accessibility` | WCAG/ADA violations (real axe-core scan) |
| `test_performance.py` | `performance` | Pages exceeding a load-time budget |
| `test_responsive.py` | `performance` | Horizontal overflow / broken mobile layout |
| `test_seo_basics.py` | `seo` | Missing/oversized titles, missing H1 |

Run a subset with markers, e.g. `python -m pytest -m smoke` for a fast pre-deploy check,
or `python -m pytest -m accessibility` for a compliance-only scan.

Note: the accessibility suite currently reports 3 real failures against the public
demo site (a genuine color-contrast issue and an unlabeled dropdown) — that's axe-core
correctly finding actual WCAG violations, not a broken test. It's a good example to
show a prospective client of what the report looks like when it finds something real.

## Running locally

```bash
python -m venv venv
source venv/Scripts/activate      # Windows Git Bash; use venv\Scripts\activate.bat for cmd.exe
pip install -r requirements.txt
python -m playwright install chromium

python -m pytest -v
```

Open `reports/demo_site.html` afterward to see results, with screenshots attached to any
failed test. (The filename tracks whichever `--site` config was used — see "Project
structure" above — so `demo_site.html` is what the default, no-args invocation produces.)

## Adding a new client

For most clients, start with the dynamic path — copy `sites/example.yaml`, fill in
`base_url`/`pages`/`login`, and run against `suites/generic` (see above). No new test
code needed.

Write a hand-written suite folder only for flows too specific to generalize (a
multi-step checkout, a signup wizard, anything needing custom assertions):

1. Create `suites/<client_name>/`, with an empty `__init__.py` inside it — pytest needs
   this so a same-named file (e.g. `test_login.py`) in two client folders doesn't collide
   when running the full suite together (`suites/demo_site/` and `suites/generic/` both
   have one for this reason).
2. Write one test file per user flow that matters to them. Keep `BASE_URL` at the top of
   each file so it's obvious what's being tested.
3. Add/adjust the schedule in `.github/workflows/qa-schedule.yml` if they want a
   different frequency than daily.

## Deploying / scheduling

The included GitHub Actions workflow runs the full suite daily and on manual dispatch,
uploading the HTML report + screenshots as a build artifact. To run it:

1. Push this repo to GitHub.
2. The workflow runs automatically on the cron schedule; trigger it manually from the
   Actions tab any time via "Run workflow".
3. Download the `qa-report` artifact from a run to view results.

For a client who wants live alerting instead of checking artifacts manually, extend the
final step to post a pass/fail summary to Slack or email on failure.
