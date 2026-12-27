import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from tue.models import KEY_VARIABLE, ChatModel, ModelError


@pytest.fixture
def server():
    class Handler(BaseHTTPRequestHandler):
        status, content, seen = 200, "Answer: 1912\nSure: 90", []

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self.seen.append((self.path, self.headers.get("Authorization"), body))
            data = json.dumps({"choices": [{"message": {"content": self.content}}]}).encode()
            self.send_response(self.status)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    Handler.seen = []
    httpd = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    Handler.url = f"http://127.0.0.1:{httpd.server_port}/v1"
    yield Handler
    httpd.shutdown()
    httpd.server_close()


def test_asks_a_real_server(server, monkeypatch):
    monkeypatch.setenv(KEY_VARIABLE, "a-key")
    server.content = "<think>1915? No.</think>\nAnswer: 1912\nSure: 90"
    assert ChatModel(server.url + "/", "m", reasoning="none")("system", "question") == "Answer: 1912\nSure: 90"
    [(path, key, body)] = server.seen
    assert (path, key) == ("/v1/chat/completions", "Bearer a-key")
    assert body["temperature"] == 0 and body["reasoning_effort"] == "none"
    assert [m["content"] for m in body["messages"]] == ["system", "question"]


def test_errors_are_plain_and_hold_no_key(server, monkeypatch):
    monkeypatch.setenv(KEY_VARIABLE, "a-key")
    server.status = 404
    with pytest.raises(ModelError, match="HTTP 404") as error:
        ChatModel(server.url, "m")("s", "q")
    assert "a-key" not in str(error.value)
    with pytest.raises(ModelError, match="Is it running"):
        ChatModel("http://127.0.0.1:1/v1", "m")("s", "q")
