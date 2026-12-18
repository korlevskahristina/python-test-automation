# Bugs found

Each bug has a test marked `xfail(strict=True)`: the suite stays green while the bug
exists, and the test turns red the day the bug is fixed, as a reminder to update it.

| ID | System | Title | Severity | Test |
|----|--------|-------|----------|------|
| BUG-001 | Petstore API | A pet without `name` and `photoUrls` is accepted | Medium | `tests/api/test_known_bugs.py` |
| BUG-002 | Petstore API | A text id returns 404 with a Java exception instead of 400 | Medium | `tests/api/test_known_bugs.py` |
| BUG-003 | Petstore API | Wrong data types cause `500` instead of `400` | Medium | `tests/api/test_known_bugs.py` |
| BUG-004 | Petstore API | An order with a negative quantity is accepted | High | `tests/api/test_known_bugs.py` |
| BUG-005 | Petstore API | Login succeeds with any username and password | Critical | `tests/api/test_known_bugs.py` |
| BUG-006 | Petstore API | Invalid status filter returns `200 []` instead of `400` | Low | `tests/api/test_known_bugs.py` |
| BUG-007 | Shop API | Errors are returned with HTTP status `200` | Medium | `tests/api/test_shop_api.py` |
| BUG-008 | Petstore API | A pet status outside available/pending/sold is accepted | Medium | `tests/api/test_known_bugs.py` |
| BUG-009 | Shop website | Contact form sends a message with only an email address | Low | `tests/ui/test_contact.py` |

Petstore API = `petstore.swagger.io/v2`. Shop = `automationexercise.com`. Both are public practice systems.

---

### BUG-001: A pet without required fields is accepted
**Steps:** `POST /pet` with body `{}`.
**Expected:** `400`/`405` "Invalid input": the API spec marks `name` and `photoUrls` as required.
**Actual:** `200 OK`; a pet is created with a generated id and no name.

### BUG-002: Text id leaks a Java exception
**Steps:** `GET /pet/abc`.
**Expected:** `400 Invalid ID supplied`, as documented.
**Actual:** `404` with `java.lang.NumberFormatException: For input string: "abc"`.
**Impact:** wrong status code, and internal details (language, exception class) are exposed.

### BUG-003: Wrong data types cause a server error
**Steps:** `POST /pet` with `"id": "x"` or with `"photoUrls": "not-a-list"`.
**Expected:** `400` with a validation message. **Actual:** `500 something bad happened`.
(Broken JSON is handled correctly with `400`.)

### BUG-004: Negative order quantity is accepted
**Steps:** `POST /store/order` with `"quantity": -5`.
**Expected:** `400`. **Actual:** `200`, order saved with quantity -5.

### BUG-005: Login accepts any credentials
**Steps:** `GET /user/login?username=no_such_user_xyz&password=wrong-password`.
**Expected:** `400 Invalid username/password supplied`.
**Actual:** `200` with a session ("logged in user session:…").

### BUG-006: Invalid status filter is not rejected
**Steps:** `GET /pet/findByStatus?status=nonsense`.
**Expected:** `400 Invalid status value`, as documented. **Actual:** `200` with an empty list.

### BUG-007: Shop API errors use HTTP 200
**Steps:** `POST /api/searchProduct` without the `search_product` parameter.
**Expected:** HTTP `400`. **Actual:** HTTP `200` with `{"responseCode": 400, ...}` in the body.
**Impact:** clients, monitoring and caches that look at the status code see every error as a success.

### BUG-008: Invalid pet status is accepted
**Steps:** `POST /pet` with `"status": "flying"`.
**Expected:** `400`: the spec allows only `available`, `pending`, `sold`.
**Actual:** `200`, pet saved with status "flying".

### BUG-009: Contact form accepts an empty message
**Steps:** open Contact us, fill in only the email address, click Submit, confirm the dialog.
**Expected:** name, subject and message are required.
**Actual:** "Success! Your details have been submitted successfully." The support team gets an empty message.
