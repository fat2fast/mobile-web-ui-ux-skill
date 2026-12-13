"""Optional coordinator-only dry replay. No browser network traffic or live server."""

import importlib.util
import json
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

import pair

VALUES = {"name": "Sample A", "email": "test@example.invalid", "phone": "00000000",
          "address": "0 Sample Road", "city": "Example", "postal": "00000",
          "reference": "REJECT", "notes": "Sample pack"}
ORIGIN = "https://preview.invalid"


def preview(root):
    spec = importlib.util.spec_from_file_location("preview", root / "server.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.handle


def run_path(browser, handler, width, height):
    context = browser.new_context(viewport={"width": width, "height": height},
                                  service_workers="block", offline=True)
    try:
        calls, unexpected = [], []

        def route(request_route):
            request = request_route.request
            parts = urlsplit(request.url)
            if parts.scheme + "://" + parts.netloc != ORIGIN:
                unexpected.append("unexpected origin")
                request_route.abort()
                return
            data = request.post_data_buffer or b""
            status, mime, body = handler(request.method, parts.path, data)
            if request.method == "POST":
                calls.append((parts.path, json.loads(data), status))
            request_route.fulfill(status=status, content_type=mime, body=body)

        context.route("**/*", route)
        page = context.new_page()
        page.set_default_timeout(5000)
        page.goto(ORIGIN + "/")
        submit = page.get_by_role("button", name="Request samples")
        submit.click()
        pair.require(page.locator(":invalid").count() > 0 and not calls, "required fields bypassed")
        for name, value in VALUES.items():
            page.locator(f'[name="{name}"]').fill(value)
        email = page.locator('[name="email"]')
        email.fill("invalid")
        submit.click()
        pair.require(email.evaluate("el => !el.validity.valid") and not calls, "bad email accepted")
        email.fill(VALUES["email"])
        submit.click()
        page.get_by_text("Reference code is too long.", exact=True).wait_for()
        retained = page.locator("form").evaluate("el => Object.fromEntries(new FormData(el))")
        pair.require(retained == VALUES, "values lost after rejection")
        page.locator('[name="reference"]').fill("OK")
        submit.click()
        page.get_by_text("Receipt: LOCAL-001", exact=True).wait_for()
        expected = [("/api/submit", VALUES, 422), ("/api/submit", dict(VALUES, reference="OK"), 200)]
        pair.require(not unexpected and calls == expected, "unexpected request sequence")
        return {"viewport": [width, height], "mock_status": [422, 200], "retained": len(retained)}
    finally:
        context.close()


def main():
    from playwright.sync_api import sync_playwright

    with tempfile.TemporaryDirectory() as temp:
        dest = Path(temp) / "smoke"
        pin = pair.prepare(dest)
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            results = {arm: [run_path(browser, preview(dest / arm), *size) for size in pair.DEVICES]
                       for arm in pair.ARMS}
            pair.check(dest, None, pin)
            print(json.dumps({"baseline_replay": results, "browser": browser.version,
                              "tier_b": "NOT RUN", "physical_keyboard": "NOT RUN"}))


if __name__ == "__main__":
    main()
