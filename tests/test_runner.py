import pytest

from ytp import runner, store
from tests import fakes


def new(topic="AWS outage"):
    return store.create(topic).slug


def approve(slug, gate):
    ep = store.load(slug)
    ep.done[f"gate:{gate}"] = True
    ep.state = "queued"
    store.save(ep)


def test_advance_until_script_gate():
    slug = new()
    ep = runner.run_episode(slug, fakes.make())
    assert ep.state == "awaiting_script_review"
    assert fakes.calls == {"research": 1, "script": 1}
    assert (store.folder(slug) / "script" / "script.json").exists()


def test_resume_after_crash_does_not_repeat_finished_stages():
    slug = new()
    impls = fakes.make(fail_once={"voiceover"})
    runner.run_episode(slug, impls)
    approve(slug, "script")
    with pytest.raises(runner.StageFailed):
        runner.run_episode(slug, impls)
    ep = runner.run_episode(slug, impls)  # explicit rerun of a failed episode
    assert fakes.calls["research"] == 1 and fakes.calls["script"] == 1
    assert fakes.calls["voiceover"] == 2
    assert ep.state == "awaiting_final_review"


def test_failure_is_recorded_and_earlier_files_untouched():
    slug = new()
    impls = fakes.make(fail_always={"voiceover"})
    runner.run_episode(slug, impls)
    script_file = store.folder(slug) / "script" / "script.json"
    before = script_file.read_text()
    approve(slug, "script")
    with pytest.raises(runner.StageFailed):
        runner.run_episode(slug, impls)
    ep = store.load(slug)
    assert ep.state == "failed"
    last = ep.history[-1]
    assert (last.kind, last.stage) == ("failed", "voiceover") and "provider error" in last.text
    assert script_file.read_text() == before
    # half-written output never appears as a finished folder
    assert not (store.folder(slug) / "audio").exists()
    assert not (store.folder(slug) / ".tmp-audio").exists()


def test_from_reruns_that_stage_and_everything_after():
    slug = new()
    impls = fakes.make()
    runner.run_episode(slug, impls)
    approve(slug, "script")
    runner.run_episode(slug, impls)
    ep = runner.run_episode(slug, impls, frm="script")
    assert fakes.calls["research"] == 1 and fakes.calls["script"] == 2
    # the script gate was reset too, so it waits for review again
    assert ep.state == "awaiting_script_review"
    assert not ep.done.get("voiceover")
