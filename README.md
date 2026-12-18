# Python Test Automation: API + UI

[![Tests](https://github.com/korlevskahristina/python-test-automation/actions/workflows/tests.yml/badge.svg)](https://github.com/korlevskahristina/python-test-automation/actions/workflows/tests.yml)
[![Allure report](https://img.shields.io/badge/Allure-live_report-ff7f2a)](https://korlevskahristina.github.io/python-test-automation/)

API and browser tests written in **Python** with **pytest**:

- **API:** the [Swagger Petstore](https://petstore.swagger.io) REST API (pets, orders, users) and the
  [Automation Exercise](https://automationexercise.com/api_list) shop API.
- **UI:** the [Automation Exercise](https://automationexercise.com) online shop: products, search, cart, sign-up, login, checkout, contact form.

**72 tests** (43 API + 29 UI) · pytest · requests · Pydantic · Playwright for Python · Allure · pytest-html · GitHub Actions

## What is tested

**API**

| Area | Scenarios |
|------|-----------|
| Pets | create, get, update (JSON and form data), delete, delete twice, not found, search by status, unusual names (unicode, emoji, 255 chars, HTML, SQL-like) |
| Store & users | place/get/delete order, inventory, create/get/update/delete user, login |
| Contract | every response is parsed with a **Pydantic model**, so a missing field or wrong type fails the test |
| Negative | missing fields, wrong data types, broken JSON, negative quantity, invalid status, wrong HTTP method |
| Shop API | product and brand lists, search (data-driven), missing parameter, wrong method, unknown user |

**UI**

| Area | Scenarios |
|------|-----------|
| Products | all products shown (count checked against the API), search (UI results = API results), product details, category and brand filters |
| Cart | add product, same product twice, several products with line totals, quantity from details page (1/4/10), remove product, checkout needs login |
| Account | **full sign-up journey** and account deletion, existing email refused, login, wrong password, unknown user, empty form, logout |
| Checkout | delivery and billing address match the account, order total = sum of lines; cart is kept after logging in |
| Contact | form with **file upload**, required email, invalid email format |

The checkout tests stop before the payment page on purpose: card numbers don't belong in a shared public test site,
and the order review already covers the business logic.

## Bugs found

**9 bugs**, written up in [BUGS.md](BUGS.md) with steps, expected/actual and impact. Each one has a test marked
`xfail(strict=True)`, so it turns red once the bug is fixed.

| ID | Bug | Severity |
|----|-----|----------|
| BUG-001 | A pet without required fields is accepted | Medium |
| BUG-002 | A text id leaks a Java exception | Medium |
| BUG-003 | Wrong data types cause `500` | Medium |
| BUG-004 | Negative order quantity is accepted | High |
| BUG-005 | Login accepts any username and password | Critical |
| BUG-006 | Invalid status filter isn't rejected | Low |
| BUG-007 | Shop API errors use HTTP 200 | Medium |
| BUG-008 | Invalid pet status is accepted | Medium |
| BUG-009 | Contact form accepts an empty message | Low |

## How it's built

```
src/
  api/          BaseClient (requests.Session + logging), PetstoreClient, ShopApiClient, Pydantic models
  pages/        Page Objects: products, product details, cart, checkout, login/sign-up, contact
  data/         test data builders (build_pet, build_order, build_user, shop_account)
  config.py     URLs and timeouts from environment variables
tests/
  api/          API tests + fixtures that create test data and clean it up afterwards
  ui/           browser tests + fixtures (page objects, ad blocking, API-created test accounts)
pytest.ini      markers (smoke, api, ui), reports, screenshots/videos/traces on failure
allurerc.mjs    Allure report settings
```

- **Fixtures with cleanup:** `pet`, `user` and `account` create data before a test and delete it afterwards with `yield`.
- **API for setup, UI for the test:** login and checkout tests create their account through the API (fast), then test in the browser.
- **Data-driven tests** with `@pytest.mark.parametrize`.
- **Request logging:** every API call is logged, so a failing test shows exactly what was sent and received.
- **Allure report:** tests are grouped by area (API tests → Pets, Website tests → Cart, ...) with readable names.
  Page-object actions are report steps ("Add Blue Top to the cart"), every API call shows its request and response
  (passwords masked), and failed UI tests get a screenshot. Retries are shown, so a rerun is never hidden.
- **Ad blocking:** the site's ads cover buttons at random; blocking them makes tests stable without changing what is tested.

### Making tests reliable on public sites

Both systems are shared public demos, and the first runs found four kinds of flakiness. Each was investigated, not just retried:

| Symptom | Cause (how it was found) | Fix |
|---------|-------------------------|-----|
| "Add to cart" sometimes did nothing | the trace showed no request was sent: the click happened before the new page had loaded its scripts | `click_and_wait()` waits for the page load after navigation clicks |
| A product card click missed | screenshot: a hover overlay slides over the card | click the overlay's button, like a real user |
| Random timeouts with 4 browsers | screenshot: *"This website is under heavy load (queue full)"* | UI tests run 2 at a time; that page (or a *503* answer to "Add to cart") raises `SiteOverloaded`, and **only that error** is retried |
| On GitHub Actions, every UI test failed with a blank page | the trace showed *403 Forbidden* from Cloudflare: the shop sometimes blocks cloud servers (never a normal computer) | each run checks the site once first; if Cloudflare blocks the machine, UI tests are **skipped with the reason** and the run shows a warning, so a red run always means a real problem |

## Run it

Needs Python 3.12 or newer.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium

pytest                       # everything (report: reports/report.html)
pytest -m api -n 4           # API tests, 4 in parallel
pytest -m ui -n 2            # browser tests
pytest -m smoke              # quick health check
pytest -m ui --headed        # watch the browser
```

### Allure report

The tests write Allure results on every run. Making the report needs Node.js:

```bash
npm install                  # once
npm run report               # build the report from the last run
npm run report:open          # open it in the browser
```

## CI

[GitHub Actions](.github/workflows/tests.yml) runs on every push, pull request and every night, with API and UI tests as two
parallel jobs. Each uploads its HTML report; UI failures also upload screenshots, videos and Playwright traces.
On the main branch a third job combines both into one **Allure report** and publishes it on
[GitHub Pages](https://korlevskahristina.github.io/python-test-automation/), keeping the history of earlier runs
(trends and flaky-test detection).
