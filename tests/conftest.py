import pytest


@pytest.fixture(autouse=True)
def ytp_home(tmp_path, monkeypatch):
    """Every test gets its own episodes folder and no real providers or webhooks."""
    monkeypatch.setenv("YTP_HOME", str(tmp_path / "episodes"))
    monkeypatch.setenv("YTP_PROVIDERS", "fake")
    monkeypatch.delenv("YTP_NOTIFY_WEBHOOK", raising=False)
    return tmp_path / "episodes"
