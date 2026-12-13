import os

import pytest

from ytp import store
from ytp.schemas import Episode


def test_atomic_save_keeps_old_file_when_write_is_interrupted(monkeypatch):
    ep = store.create("AWS outage")
    before = (store.folder(ep.slug) / "episode.json").read_text()

    def crash(*_):
        raise OSError("disk full")

    monkeypatch.setattr(os, "replace", crash)
    ep.state = "failed"
    with pytest.raises(OSError):
        store.save(ep)
    assert (store.folder(ep.slug) / "episode.json").read_text() == before
    assert Episode.model_validate_json(before).state == "proposed"


def test_stale_lock_from_dead_process_is_removed():
    ep = store.create("AWS outage")
    (store.folder(ep.slug) / ".lock").write_text("999999")  # no such process
    with store.lock(ep.slug):
        assert (store.folder(ep.slug) / ".lock").read_text() == str(os.getpid())
    assert not (store.folder(ep.slug) / ".lock").exists()


def test_live_lock_refuses_second_runner():
    ep = store.create("AWS outage")
    with store.lock(ep.slug):
        with pytest.raises(store.EpisodeError, match="being run"):
            with store.lock(ep.slug):
                pass
