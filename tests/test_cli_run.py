from typer.testing import CliRunner

from tests import fakes
from ytp import stages, store
from ytp.cli import app

run = CliRunner().invoke


def use(monkeypatch, impls):
    monkeypatch.setattr(stages, "implementations", lambda: impls)


def test_run_and_status_show_gate(monkeypatch):
    use(monkeypatch, fakes.make())
    run(app, ["new", "AWS outage"])
    r = run(app, ["run", "aws-outage"])
    assert r.exit_code == 0 and "awaiting_script_review" in r.output
    r = run(app, ["status", "aws-outage"])
    assert "awaiting_script_review" in r.output and "research, script" in r.output


def test_status_shows_failure_with_error_text(monkeypatch):
    use(monkeypatch, fakes.make(fail_always={"research"}))
    run(app, ["new", "AWS outage"])
    assert run(app, ["run", "aws-outage"]).exit_code == 1
    r = run(app, ["status", "aws-outage"])
    assert "failed" in r.output and "research" in r.output and "provider error" in r.output


def test_batch_continues_past_a_failing_episode(monkeypatch):
    impls = fakes.make()
    good = impls["research"]

    def research(ep, out, note):
        if ep.slug == "b":
            raise RuntimeError("API down")
        good(ep, out, note)

    use(monkeypatch, {**impls, "research": research})
    for s in "abc":
        run(app, ["new", f"episode {s}", "--slug", s])
    r = run(app, ["run", "--all"])
    assert r.exit_code == 1
    assert "a: awaiting_script_review" in r.output and "c: awaiting_script_review" in r.output
    assert "b: failed" in r.output and "API down" in r.output
    assert store.load("b").state == "failed"


def test_run_needs_exactly_one_target():
    assert run(app, ["run"]).exit_code == 1
