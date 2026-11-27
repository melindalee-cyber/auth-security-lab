import os
from time import monotonic

from flask import Flask, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        LAB_USERNAME=os.environ.get("LAB_USERNAME", "lab-user"),
        LAB_PASSWORD_HASH=os.environ.get("LAB_PASSWORD_HASH")
        or generate_password_hash("local-demo-only"),
        MAX_FAILED_ATTEMPTS=5,
        RATE_LIMIT_WINDOW_SECONDS=60,
    )
    if test_config:
        app.config.update(test_config)

    failed_attempts = {}

    @app.get("/")
    def home():
        return jsonify(message="Local authentication security lab")

    @app.post("/login")
    def login():
        credentials = request.get_json(silent=True)
        if not isinstance(credentials, dict):
            return jsonify(error="Expected a JSON object"), 400

        username = credentials.get("username")
        password = credentials.get("password")
        if not isinstance(username, str) or not isinstance(password, str):
            return jsonify(error="Username and password are required"), 400

        now = monotonic()
        client = request.remote_addr or "unknown"
        window_start, failures = failed_attempts.get(client, (now, 0))
        if now - window_start >= app.config["RATE_LIMIT_WINDOW_SECONDS"]:
            window_start, failures = now, 0
        if failures >= app.config["MAX_FAILED_ATTEMPTS"]:
            failed_attempts[client] = (window_start, failures)
            return jsonify(error="Too many failed attempts"), 429

        username_matches = username == app.config["LAB_USERNAME"]
        password_matches = check_password_hash(
            app.config["LAB_PASSWORD_HASH"], password
        )
        if not (username_matches and password_matches):
            failed_attempts[client] = (window_start, failures + 1)
            return jsonify(error="Invalid credentials"), 401

        failed_attempts.pop(client, None)
        return jsonify(message="Authentication successful"), 200

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)
