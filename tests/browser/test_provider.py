import json
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import pytest

from atf_py.core import compare
from atf_py.reporting import CaseIdentity
from atf_py.ui import NetworkValidation

PAGE = b"""<!doctype html><meta charset=utf-8><title>Provider contract</title>
<label>Input <input id=input></label><select id=selector><option>First</option><option>Second</option></select>
<button id=action>Observe value</button><output id=result></output>
<script>action.onclick = async () => {
  const response = await fetch('/observed');
  result.textContent = input.value + ' / ' + selector.value + ' / ' + (await response.json()).state;
};</script>"""


class ContractPage(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/observed":
            kind, payload = "application/json", b'{"state":"confirmed","token":"fixture-private-value"}'
        else:
            kind, payload = "text/html; charset=utf-8", PAGE
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, _format, *_args):
        pass


@pytest.fixture
def component_url() -> Iterator[str]:
    with ThreadingHTTPServer(("127.0.0.1", 0), ContractPage) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join(timeout=3)


@pytest.mark.browser
def test_real_provider_contract(audited_case, component_url):
    def body(ui):
        ui.browser.capture_traffic(component_url)
        ui.open(component_url)
        ui.fill("Enter the component value", "#input", "ATF")
        ui.select("Choose the second option", "#selector", "Second")
        marker = ui.browser.traffic_marker()
        ui.click("Read the component result", "#action")
        result = ui.wait(
            "Component result settles", lambda: ui.observe("#result"), lambda value: bool(value.text)
        )
        rows = ui.wait(
            "Original browser response is retained",
            lambda: [row for row in ui.browser.traffic_since(marker) if row.path == "/observed"],
            bool,
        )
        response = rows[0]
        payload = json.loads(response.response_json)
        ui.validate(
            "Component reports the chosen value",
            [compare("UI result", "ATF / Second / confirmed", result.text)],
            [
                NetworkValidation(
                    response,
                    (
                        compare("HTTP status", 200, response.status),
                        compare("Response state", "confirmed", payload.get("state")),
                        compare("Private field is redacted", "[redacted]", payload.get("token")),
                    ),
                ),
            ],
        )

    audited_case(
        CaseIdentity(
            "ProviderComponent",
            "test_real_provider_contract",
            "Real browser provider contract",
            "atf.browser",
        ),
        body,
    )
