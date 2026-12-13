"""File contracts between stages. Each stage owns one of these files; later changes may add fields."""
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Model(BaseModel):
    # extra fields allowed so later changes can extend a contract without breaking earlier files
    model_config = ConfigDict(extra="allow")


class Event(Model):
    at: str = Field(default_factory=now)
    kind: str  # created, started, done, failed, gate, approved, rejected, revision, qa
    stage: str | None = None
    text: str = ""


class Episode(Model):
    slug: str
    topic: str
    format: Literal["deep_dive", "countdown"] = "deep_dive"
    state: str = "proposed"  # proposed, running:<stage>, awaiting_script_review, awaiting_final_review, failed, published
    created: str = Field(default_factory=now)
    done: dict[str, bool] = {}
    notes: dict[str, str] = {}  # revision notes for a stage's next run
    revisions: dict[str, int] = {}  # automatic QA revisions used per gate
    ready: bool | None = None  # QA verdict before the final gate
    qa_findings: list[dict] = []
    history: list[Event] = []


class Source(Model):
    id: str
    url: str
    title: str = ""
    publisher: str = ""
    kind: Literal["official", "company_blog", "news", "other"] = "news"
    accessed: str = ""


class FactSheet(Model):
    incidents: list[dict]
    sources: list[Source]
    conflicts: list[dict] = []


class Script(Model):
    title: str
    scenes: list[dict]
    short: dict | None = None


class Timings(Model):
    scenes: list[dict]  # [{id, start, end, words: [[word, start, end], ...]}]


class Metadata(Model):
    title: str
    description: str
    tags: list[str] = []
    chapters: list[dict] = []


class PublishResult(Model):
    video_id: str
    url: str
    publish_at: str | None = None
    short_id: str | None = None
    warnings: list[str] = []
