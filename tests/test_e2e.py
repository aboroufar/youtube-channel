import shutil
from pathlib import Path

import pytest
from typer.testing import CliRunner

from ytp import store
from ytp.cli import app

cli = CliRunner().invoke
FIXTURE = Path(__file__).resolve().parents[1] / "episodes" / "sample-aws-us-east-1-2025-10"
LAYOUT = ["episode.json", "REVIEW.md", "research/factsheet.json", "script/script.json", "audio/voice.mp3",
          "audio/timings.json", "render/final.mp4", "render/short.mp4", "render/captions.srt",
          "package/thumbnail.png", "package/metadata.json", "publish/youtube.json"]


def full_run(slug):
    steps = [["run", slug], ["approve", slug], ["run", slug], ["approve", slug], ["run", slug]]
    states = []
    for args in steps:
        r = cli(app, args)
        assert r.exit_code == 0, r.output
        states.append(store.load(slug).state)
    return states


@pytest.mark.parametrize("source", ["fixture", "new"])
def test_sample_episode_goes_end_to_end(ytp_home, source):
    if source == "fixture":
        shutil.copytree(FIXTURE, ytp_home / FIXTURE.name)
        slug = FIXTURE.name
    else:
        assert cli(app, ["new", "AWS us-east-1 outage, 20 October 2025 (DynamoDB DNS)"]).exit_code == 0
        slug = store.slugify("AWS us-east-1 outage, 20 October 2025 (DynamoDB DNS)")
    states = full_run(slug)
    assert states == ["awaiting_script_review", "queued", "awaiting_final_review", "queued", "published"]
    d = store.folder(slug)
    missing = [p for p in LAYOUT if not (d / p).exists()]
    assert not missing, missing
    assert store.load(slug).ready is True
