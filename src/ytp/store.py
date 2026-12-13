"""Episodes on disk: one folder each, episode.json written atomically, one runner at a time per episode."""
import os
import re
from contextlib import contextmanager
from pathlib import Path

from .schemas import Episode, Event


class EpisodeError(Exception):
    pass


def home() -> Path:
    return Path(os.environ.get("YTP_HOME", "episodes"))


def slugify(topic: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")
    return s[:60].rstrip("-") or "episode"


def folder(slug: str) -> Path:
    return home() / slug


def create(topic: str, fmt: str = "deep_dive", slug: str | None = None) -> Episode:
    slug = slug or slugify(topic)
    d = folder(slug)
    if (d / "episode.json").exists():
        raise EpisodeError(f"episode '{slug}' already exists; nothing changed")
    d.mkdir(parents=True, exist_ok=True)
    ep = Episode(slug=slug, topic=topic, format=fmt, history=[Event(kind="created", text=topic)])
    save(ep)
    return ep


def load(slug: str) -> Episode:
    p = folder(slug) / "episode.json"
    if not p.exists():
        raise EpisodeError(f"no episode '{slug}'")
    return Episode.model_validate_json(p.read_text())


def save(ep: Episode) -> None:
    p = folder(ep.slug) / "episode.json"
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(ep.model_dump_json(indent=2))
    os.replace(tmp, p)  # atomic: readers see the old or the new file, never half of one


def all_slugs() -> list[str]:
    return sorted(p.parent.name for p in home().glob("*/episode.json"))


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


@contextmanager
def lock(slug: str):
    """Refuse a second runner on the same episode; a lock left by a dead process is removed."""
    p = folder(slug) / ".lock"
    if p.exists():
        try:
            pid = int(p.read_text().strip() or 0)
        except ValueError:
            pid = 0
        if pid and _alive(pid):
            raise EpisodeError(f"episode '{slug}' is being run by process {pid}")
        p.unlink()
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise EpisodeError(f"episode '{slug}' is being run by another process")
    with os.fdopen(fd, "w") as f:
        f.write(str(os.getpid()))
    try:
        yield
    finally:
        p.unlink(missing_ok=True)
