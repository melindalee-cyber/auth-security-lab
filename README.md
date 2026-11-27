# Authentication Security Lab

A loopback-only Flask demo with focused tests for login behavior and basic
per-client rate limiting. This replaces password-list automation with fixed,
deterministic test cases; it does not use Hydra or attempt credential guessing.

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

## Run the tests

```bash
pytest -q
```

The tests cover a valid login, invalid credentials, malformed input, and the
rate-limit response after a small number of failed attempts.

## Limitations

This is an educational example, not production authentication. Its in-memory
rate limiter resets when the process restarts and is not shared across workers.
Production systems should use established identity services, secure session
handling, persistent/distributed rate limiting, monitoring, and appropriate
account recovery and lockout protections.
