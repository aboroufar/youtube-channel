"""Stage implementations by name. Real stages are added by later changes (research, script, voiceover...)."""
import os

REAL: dict = {}  # filled as stage modules land, e.g. REAL["research"] = research.run
CHECKS: list = []  # quality checks run before the final gate (add-quality-analyzers)


def implementations() -> dict:
    if os.environ.get("YTP_PROVIDERS") == "fake":
        from ..providers.fake import fake_stages
        return fake_stages()
    return dict(REAL)


def checks() -> list:
    return list(CHECKS)
