# Local Authentication Security Audit Suite

A self-contained local lab for reviewing authentication behavior, debugging
application responses, and validating basic defensive controls. It uses fixed,
deterministic test cases rather than dictionary-based credential attempts. The
lab covers an HTTP endpoint only; it does not test SSH or other network services.

## Lab Architecture

1. **Target web application:** A lightweight Flask app bound to
   `127.0.0.1:5000`.
2. **Test data:** Explicit valid, invalid, and malformed test cases; no password
   dictionaries or credential-generation loops.
3. **Audit engine:** Pytest checks expected response codes and JSON messages,
   including rate limiting after repeated failures.

## Lab Screenshot

![Redacted screenshot of the local authentication lab](docs/local-auth-lab-redacted.png)

*The original terminal output and displayed credentials have been redacted. The
current project uses fixed defensive tests rather than automated credential
guessing.*

## Technical Challenge & Resolution

Authentication tests can produce misleading results if they rely on a response
message alone or assume that every rejection uses the same HTTP status. This
suite asserts both the expected status and structured response for each fixed
case, and verifies that repeated failures receive a `429 Too Many Requests`
response. These checks make the audit results deterministic without attempting
credential discovery.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

The app listens on `127.0.0.1:5000` only. The demo credentials are
`lab-user` / `local-demo-only`; they are intentionally public and must never be
used for a real service.

To try a login, send one request to the local demo:

```bash
curl -i http://127.0.0.1:5000/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"lab-user","password":"local-demo-only"}'
```

## Run the audit tests

```bash
pytest -q
```

The tests cover a valid login, invalid credentials, malformed input, and the
rate-limit response after a small number of failed attempts.

## Practice detection policies offline

Run the fixed synthetic event scenario and adjust the policy settings:

```bash
python defense_simulator.py --threshold 4 --window-seconds 60
```

The simulator replays a small event sequence against a per-source/account
threshold, showing when an alert is raised, a subsequent event is rate-limited,
and old events expire from the window. Try different positive thresholds and
windows to compare outcomes. It uses reserved example addresses and sends no
requests, tests no passwords, and does not connect to a service.

## Defensive Remediation Guidance

For production authentication systems, consider:

* **Rate limiting and monitoring:** Apply per-account and per-source throttles
  with alerting. Host-level tools such as Fail2ban can complement application
  controls where appropriate.
* **Account protection:** Use carefully designed lockout or step-up
  authentication policies to reduce repeated guessing without enabling easy
  denial of service against users.
* **Modern authentication:** Prefer phishing-resistant MFA or public-key-based
  authentication where supported.

This is an educational example, not production authentication. Its in-memory
rate limiter resets when the process restarts and is not shared across workers.
Production systems should use established identity services, secure session
handling, persistent/distributed rate limiting, monitoring, and appropriate
account recovery protections.
