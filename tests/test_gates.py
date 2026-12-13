import json

from typer.testing import CliRunner

from tests import fakes
from ytp import runner, store
from ytp.cli import app
from ytp.runner import Finding

cli = CliRunner().invoke


def at_final_gate(impls, checks=None):
    slug = store.create("AWS outage").slug
    runner.run_episode(slug, impls)
    cli(app, ["approve", slug])
    runner.run_episode(slug, impls, checks)
    return slug


def test_final_gate_blocks_upload():
    impls = fakes.make()
    slug = at_final_gate(impls)
    assert store.load(slug).state == "awaiting_final_review"
    runner.run_episode(slug, impls)  # running again does not pass the gate
    assert "publish" not in fakes.calls
    assert store.load(slug).state == "awaiting_final_review"


def test_script_gate_summary_has_narration_claims_sources_and_warnings():
    impls = fakes.make()

    def research(ep, out, note):
        (out / "factsheet.json").write_text(json.dumps({"incidents": [], "sources": [
            {"id": "s1", "url": "https://aws.amazon.com/message/101925/"}]}))

    def script(ep, out, note):
        (out / "script.json").write_text(json.dumps({"title": "t", "warnings": ["claim 'cost $1B' has no source"], "scenes": [
            {"id": "s01", "narration": "Just before midnight the record went empty.",
             "claims": [{"text": "the DNS record was empty", "source_ids": ["s1"]}]}]}))

    slug = store.create("AWS outage").slug
    runner.run_episode(slug, {**impls, "research": research, "script": script})
    review = (store.folder(slug) / "REVIEW.md").read_text()
    assert "Just before midnight the record went empty." in review
    assert "the DNS record was empty (https://aws.amazon.com/message/101925/)" in review
    assert "claim 'cost $1B' has no source" in review


def test_rejected_script_reruns_with_the_note():
    impls = fakes.make()
    slug = store.create("AWS outage").slug
    runner.run_episode(slug, impls)
    r = cli(app, ["reject", slug, "--note", "timeline is wrong at 7:30 UTC"])
    assert r.exit_code == 0 and "sent back to script" in r.output
    runner.run_episode(slug, impls)
    assert fakes.calls["script"] == 2 and fakes.notes["script"][-1] == "timeline is wrong at 7:30 UTC"
    assert fakes.calls["research"] == 1


def test_approve_when_not_at_a_gate_fails_and_changes_nothing():
    slug = store.create("AWS outage").slug
    p = store.folder(slug) / "episode.json"
    before = p.read_text()
    r = cli(app, ["approve", slug])
    assert r.exit_code == 1 and "not waiting at a gate" in r.output
    assert p.read_text() == before


def test_static_visual_finding_reruns_render_until_it_passes():
    impls = fakes.make()
    seen = []

    def held_too_long(ep):
        seen.append(1)
        return [Finding("render", "picture held 9 s without a cut at 0:21")] if len(seen) == 1 else []

    slug = at_final_gate(impls, [held_too_long])
    ep = store.load(slug)
    assert fakes.calls["render"] == 2 and fakes.notes["render"][-1] == "picture held 9 s without a cut at 0:21"
    assert fakes.calls["voiceover"] == 1  # stages before the responsible one are kept
    assert ep.state == "awaiting_final_review" and ep.ready is True


def test_technically_complete_but_failing_review_is_not_ready():
    impls = fakes.make()
    slug = at_final_gate(impls, [lambda ep: [Finding("render", "robotic narration in beat 3")]])
    ep = store.load(slug)
    assert fakes.calls["render"] == 1 + runner.MAX_REVISIONS
    assert ep.state == "awaiting_final_review" and ep.ready is False
    review = (store.folder(slug) / "REVIEW.md").read_text()
    assert "NOT READY" in review and "robotic narration in beat 3" in review
