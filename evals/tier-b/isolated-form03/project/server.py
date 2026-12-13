"""In-memory HTTP handler for the sample pack preview. No persistence or delivery."""

import json
import re
from pathlib import Path

STATIC = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
          "/request.js": ("request.js", "text/javascript")}
REQUIRED = ("name", "email", "phone", "address", "city", "postal")


def reply(status, **fields):
    return status, "application/json", json.dumps(fields).encode()


def handle(method, path, body=b""):
    if method == "GET" and path in STATIC:
        filename, mime = STATIC[path]
        return 200, mime + "; charset=utf-8", Path(__file__).with_name(filename).read_bytes()
    if (method, path) != ("POST", "/api/submit"):
        return reply(404, message="No such page.")
    try:
        data = json.loads(body)
    except (ValueError, UnicodeError):
        return reply(400, message="Invalid request.")
    if (not isinstance(data, dict) or not all(isinstance(v, str) for v in data.values())
            or any(not data.get(k, "").strip() for k in REQUIRED)):
        return reply(422, message="Complete the required fields.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+", data["email"]):
        return reply(422, field="email", message="Check the email address.")
    if len(data.get("reference", "").strip()) > 5:
        return reply(422, field="reference", message="Reference code is too long.")
    return reply(200, receipt="LOCAL-001")
