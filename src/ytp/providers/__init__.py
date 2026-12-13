"""One small interface per kind of external service, so each provider can be swapped.

YTP_PROVIDERS=fake selects offline fakes (tests, CI, dry runs). Real providers are added by later changes.
"""
import os
from typing import Protocol


class LLM(Protocol):
    def complete(self, prompt: str, schema: dict | None = None) -> dict: ...


class TTS(Protocol):
    def speak(self, text: str, previous: str = "", next: str = "") -> tuple[bytes, list[list]]:
        """Returns audio bytes and word timings [[word, start, end], ...]."""


class ImageGen(Protocol):
    def generate(self, prompt: str, refs: list[bytes] = ()) -> bytes: ...


class VideoGen(Protocol):
    def generate(self, prompt: str, image: bytes | None = None, seconds: float = 6) -> bytes: ...


class Uploader(Protocol):
    def upload(self, video: bytes, metadata: dict, publish_at: str | None = None) -> dict: ...


KINDS = ("llm", "tts", "image", "video", "uploader")
REAL: dict = {}  # kind -> factory, registered by the changes that add real providers


def load_env(path: str = ".env") -> None:
    """Read KEY=value lines from the project's .env without overriding the real environment."""
    try:
        lines = open(path).read().splitlines()
    except OSError:
        return
    for line in lines:
        k, sep, v = line.partition("=")
        if sep and k.strip().isidentifier() and not k.strip().startswith("#"):
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def _real(kind: str):
    if kind == "llm" and os.environ.get("GEMINI_API_KEY"):
        from .gemini import GeminiLLM
        return GeminiLLM
    if kind == "tts" and os.environ.get("ELEVENLABS_API_KEY"):
        from .elevenlabs import ElevenLabsTTS
        return ElevenLabsTTS
    return REAL.get(kind)


def get(kind: str):
    if kind not in KINDS:
        raise KeyError(f"unknown provider kind '{kind}'")
    if os.environ.get("YTP_PROVIDERS") == "fake":
        from . import fake
        return fake.PROVIDERS[kind]()
    load_env()
    factory = _real(kind)
    if not factory:
        raise NotImplementedError(f"no real '{kind}' provider configured; add its key to .env or set YTP_PROVIDERS=fake")
    return factory()
