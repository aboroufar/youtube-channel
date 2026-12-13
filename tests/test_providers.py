import pytest
from typer.testing import CliRunner

from ytp import providers, store
from ytp.cli import app
from ytp.schemas import FactSheet, Script

cli = CliRunner().invoke


def test_fake_registry_gives_every_kind():
    for kind in providers.KINDS:
        assert providers.get(kind) is not None


def test_real_mode_without_provider_explains(monkeypatch, tmp_path):
    monkeypatch.delenv("YTP_PROVIDERS")
    monkeypatch.chdir(tmp_path)  # no project .env here
    for k in ("ELEVENLABS_API_KEY", "GEMINI_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    with pytest.raises(NotImplementedError, match="YTP_PROVIDERS=fake"):
        providers.get("tts")


def test_cli_run_with_fake_providers_reaches_script_gate():
    assert cli(app, ["new", "AWS us-east-1 outage October 2025"]).exit_code == 0
    r = cli(app, ["run", "aws-us-east-1-outage-october-2025"])
    assert r.exit_code == 0 and "awaiting_script_review" in r.output
    d = store.folder("aws-us-east-1-outage-october-2025")
    FactSheet.model_validate_json((d / "research" / "factsheet.json").read_text())
    Script.model_validate_json((d / "script" / "script.json").read_text())
    assert (d / "REVIEW.md").exists()
