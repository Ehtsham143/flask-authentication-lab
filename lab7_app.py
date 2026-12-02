from flask import Flask, request, make_response, jsonify
from functools import wraps
import hmac
import json
import os
from pathlib import Path

app = Flask(__name__)

USERNAME = os.environ.get("APP_USERNAME")
PASSWORD = os.environ.get("APP_PASSWORD")


def requires_auth(view_function):
    @wraps(view_function)
    def decorated(*args, **kwargs):
        auth = request.authorization
        valid_login = (
            auth is not None
            and USERNAME is not None
            and PASSWORD is not None
            and hmac.compare_digest(auth.username, USERNAME)
            and hmac.compare_digest(auth.password, PASSWORD)
        )
        if valid_login:
            return view_function(*args, **kwargs)

        response = make_response("Authentication required", 401)
        response.headers["WWW-Authenticate"] = 'Basic realm="Login Required"'
        return response

    return decorated


@app.route("/")
@requires_auth
def index():
    return "Welcome. Visit /records to view protected data."


@app.route("/status")
@requires_auth
def status():
    return jsonify({"status": "authenticated"})


@app.route("/records")
@requires_auth
def get_records():
    file_path = Path("records.json")
    if not file_path.exists():
        return jsonify({"error": "records.json not found"}), 404

    with file_path.open("r", encoding="utf-8") as file:
        records = json.load(file)

    return jsonify(records)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
