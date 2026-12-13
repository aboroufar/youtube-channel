import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from tests import fakes
from ytp import runner, store
from ytp.notify import notify


@pytest.fixture
def webhook(monkeypatch):
    """A local webhook that records posts and answers with the status in `state['code']`."""
    state = {"code": 200, "posts": []}

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            state["posts"].append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self.send_response(state["code"])
            self.end_headers()

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.setenv("YTP_NOTIFY_WEBHOOK", f"http://127.0.0.1:{srv.server_port}/hook")
    yield state
    srv.shutdown()


def test_posts_text_on_200(webhook):
    assert notify("hello") is None
    assert webhook["posts"] == [{"text": "hello"}]


def test_returns_error_on_500_instead_of_raising(webhook):
    webhook["code"] = 500
    assert "500" in notify("hello")


def test_gate_message_names_slug_gate_and_review_path(webhook):
    slug = store.create("AWS outage").slug
    runner.run_episode(slug, fakes.make())
    text = webhook["posts"][-1]["text"]
    assert slug in text and "script review" in text and "REVIEW.md" in text


def test_webhook_down_does_not_stop_the_gate(webhook):
    webhook["code"] = 500
    slug = store.create("AWS outage").slug
    ep = runner.run_episode(slug, fakes.make())
    assert ep.state == "awaiting_script_review"
    assert any(e.kind == "notify_failed" and "500" in e.text for e in store.load(slug).history)


def test_failure_is_notified(webhook):
    slug = store.create("AWS outage").slug
    with pytest.raises(runner.StageFailed):
        runner.run_episode(slug, fakes.make(fail_always={"research"}))
    assert "research" in webhook["posts"][-1]["text"] and "failed" in webhook["posts"][-1]["text"]
