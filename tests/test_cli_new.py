from typer.testing import CliRunner

from ytp import store
from ytp.cli import app

run = CliRunner().invoke


def test_new_topic_creates_proposed_deep_dive():
    r = run(app, ["new", "AWS us-east-1 outage October 2025"])
    assert r.exit_code == 0, r.output
    ep = store.load("aws-us-east-1-outage-october-2025")
    assert (ep.topic, ep.format, ep.state) == ("AWS us-east-1 outage October 2025", "deep_dive", "proposed")
    assert ep.created


def test_countdown_format():
    run(app, ["new", "10 outages that broke the internet", "--format", "countdown"])
    assert store.load("10-outages-that-broke-the-internet").format == "countdown"


def test_duplicate_slug_is_refused_and_existing_episode_unchanged():
    run(app, ["new", "AWS outage"])
    p = store.folder("aws-outage") / "episode.json"
    before = p.read_text()
    r = run(app, ["new", "AWS Outage!"])
    assert r.exit_code == 1 and "already exists" in r.output
    assert p.read_text() == before
