"""Offline fakes: fixed, schema-valid outputs so the whole pipeline runs without keys or network."""
import json
from pathlib import Path

from .. import providers
from ..schemas import FactSheet, Metadata, PublishResult, Script, Timings


class FakeLLM:
    def complete(self, prompt, schema=None):
        return {"text": f"fake answer to: {prompt[:40]}"}


class FakeTTS:
    def speak(self, text, previous="", next=""):
        t, words = 0.0, []
        for w in text.split():
            words.append([w, round(t, 2), round(t + 0.3, 2)])
            t += 0.35
        return b"ID3fake-audio", words


class FakeImage:
    def generate(self, prompt, refs=()):
        return b"\x89PNG\r\n\x1a\nfake"


class FakeVideo:
    def generate(self, prompt, image=None, seconds=6):
        return b"fake-mp4"


class FakeUploader:
    def upload(self, video, metadata, publish_at=None):
        return {"video_id": "fake123", "url": "https://youtu.be/fake123", "publish_at": publish_at}


PROVIDERS = {"llm": FakeLLM, "tts": FakeTTS, "image": FakeImage, "video": FakeVideo, "uploader": FakeUploader}


def _write(path: Path, model) -> None:
    path.write_text(model.model_dump_json(indent=2))


def fake_stages() -> dict:
    """Stand-in stages that write the real file layout with schema-valid content."""

    def research(ep, out, note):
        _write(out / "factsheet.json", FactSheet(
            incidents=[{"summary": ep.topic, "timeline": [{"time": "06:48 UTC", "event": "outage starts", "source_ids": ["s1"]}]}],
            sources=[{"id": "s1", "url": "https://example.com/postmortem", "kind": "official"}]))

    def script(ep, out, note):
        narration = f"This is the story of {ep.topic}." + (f" Revised: {note}" if note else "")
        _write(out / "script.json", Script(title=ep.topic, scenes=[
            {"id": "s01", "narration": narration, "claims": [{"text": "outage starts at 06:48 UTC", "source_ids": ["s1"]}]}]))

    def voiceover(ep, out, note):
        scenes = json.loads((out.parent / "script" / "script.json").read_text())["scenes"]
        tts, timings, t0 = providers.get("tts"), [], 0.0
        for sc in scenes:
            audio, words = tts.speak(sc["narration"])
            end = t0 + (words[-1][2] if words else 0)
            timings.append({"id": sc["id"], "start": t0, "end": end, "words": words})
            t0 = end
        (out / "voice.mp3").write_bytes(audio)
        _write(out / "timings.json", Timings(scenes=timings))

    def render(ep, out, note):
        (out / "final.mp4").write_bytes(providers.get("video").generate(ep.topic))
        (out / "short.mp4").write_bytes(providers.get("video").generate(ep.topic, seconds=45))
        (out / "captions.srt").write_text("1\n00:00:00,000 --> 00:00:02,000\nfake caption\n")

    def package(ep, out, note):
        (out / "thumbnail.png").write_bytes(providers.get("image").generate(ep.topic))
        _write(out / "metadata.json", Metadata(title=ep.topic[:60], description=f"{ep.topic}\n\nSources:\nhttps://example.com/postmortem"))

    def publish(ep, out, note):
        meta = json.loads((out.parent / "package" / "metadata.json").read_text())
        _write(out / "youtube.json", PublishResult(**providers.get("uploader").upload(b"", meta)))

    return {"research": research, "script": script, "voiceover": voiceover,
            "render": render, "package": package, "publish": publish}
