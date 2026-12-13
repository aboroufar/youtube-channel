"""Runs an episode's steps in the one fixed order, resuming where it stopped and pausing at the review gates."""
import shutil
import traceback
from dataclasses import dataclass
from typing import Callable

from . import store
from .schemas import Episode, Event


@dataclass(frozen=True)
class Stage:
    name: str
    out: str  # output folder inside the episode, owned by this stage


@dataclass(frozen=True)
class Gate:
    name: str  # "script" or "final"


@dataclass(frozen=True)
class QA:
    gate: str = "final"


@dataclass
class Finding:
    stage: str  # the stage that must fix it
    note: str
    major: bool = True


# the only place the order is defined
STEPS = [
    Stage("research", "research"),
    Stage("script", "script"),
    Gate("script"),
    Stage("voiceover", "audio"),
    Stage("render", "render"),
    Stage("package", "package"),
    QA("final"),
    Gate("final"),
    Stage("publish", "publish"),
]
MAX_REVISIONS = 2

StageFn = Callable[..., None]  # fn(ep, out_dir, note) writes the stage's files into out_dir
CheckFn = Callable[[Episode], list[Finding]]


class StageFailed(Exception):
    pass


def key(step) -> str:
    return {Stage: lambda s: s.name, Gate: lambda s: f"gate:{s.name}", QA: lambda s: f"qa:{s.gate}"}[type(step)](step)


def index_of(name: str) -> int:
    return next(i for i, s in enumerate(STEPS) if key(s) == name)


def reset_from(ep: Episode, name: str) -> None:
    """Mark a step and everything after it as not done."""
    for s in STEPS[index_of(name):]:
        ep.done[key(s)] = False


def stage_before(gate: str) -> str:
    i = index_of(f"gate:{gate}")
    return next(key(s) for s in reversed(STEPS[:i]) if isinstance(s, Stage))


def log(ep: Episode, kind: str, stage: str | None = None, text: str = "") -> None:
    ep.history.append(Event(kind=kind, stage=stage, text=text))


def _notify(text: str, ep: Episode) -> None:
    from .notify import notify
    err = notify(text)
    if err:
        log(ep, "notify_failed", text=err)


def _review(ep: Episode, gate: str) -> None:
    from .gates import write_review
    write_review(ep, gate)


def run_stage(ep: Episode, stage: Stage, fn: StageFn) -> None:
    d = store.folder(ep.slug)
    tmp = d / f".tmp-{stage.out}"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    ep.state = f"running:{stage.name}"
    log(ep, "started", stage.name)
    store.save(ep)
    try:
        fn(ep, tmp, ep.notes.get(stage.name))
    except Exception as e:  # any stage error is recorded; earlier stages' files are untouched
        shutil.rmtree(tmp, ignore_errors=True)
        ep.state = "failed"
        log(ep, "failed", stage.name, f"{type(e).__name__}: {e}")
        _notify(f"{ep.slug}: stage '{stage.name}' failed: {e}", ep)
        store.save(ep)
        raise StageFailed(f"{stage.name}: {e}") from e
    out = d / stage.out
    shutil.rmtree(out, ignore_errors=True)
    tmp.rename(out)  # appears complete or not at all
    ep.done[stage.name] = True
    ep.notes.pop(stage.name, None)
    log(ep, "done", stage.name)
    store.save(ep)


def run_qa(ep: Episode, qa: QA, checks: list[CheckFn]) -> str | None:
    """Returns the stage to restart from when a major finding gets an automatic revision."""
    findings = [f for c in checks for f in c(ep)]
    major = [f for f in findings if f.major]
    ep.qa_findings = [f.__dict__ for f in findings]
    used = ep.revisions.get(qa.gate, 0)
    if major and used < MAX_REVISIONS:
        ep.revisions[qa.gate] = used + 1
        first = min({f.stage for f in major}, key=index_of)
        for f in major:
            ep.notes[f.stage] = (ep.notes.get(f.stage, "") + "\n" + f.note).strip()
        reset_from(ep, first)
        log(ep, "revision", first, f"round {used + 1}: " + "; ".join(f.note for f in major))
        store.save(ep)
        return first
    ep.ready = not major
    ep.done[key(qa)] = True
    log(ep, "qa", text="ready" if ep.ready else f"not ready: {len(major)} major finding(s)")
    store.save(ep)
    return None


def run_episode(slug: str, impls: dict[str, StageFn], checks: list[CheckFn] | None = None, frm: str | None = None) -> Episode:
    checks = checks or []
    with store.lock(slug):
        ep = store.load(slug)
        if frm:
            reset_from(ep, frm)
            ep.revisions.clear()
            log(ep, "rerun", frm)
        i = 0
        while i < len(STEPS):
            step, k = STEPS[i], key(STEPS[i])
            if ep.done.get(k):
                i += 1
                continue
            if isinstance(step, Gate):
                ep.state = f"awaiting_{step.name}_review"
                log(ep, "gate", text=step.name)
                _review(ep, step.name)
                _notify(f"{ep.slug}: waiting for {step.name} review, see {store.folder(ep.slug) / 'REVIEW.md'}", ep)
                store.save(ep)
                return ep
            if isinstance(step, QA):
                restart = run_qa(ep, step, checks)
                i = index_of(restart) if restart else i + 1
                continue
            if step.name not in impls:
                raise StageFailed(f"no implementation for stage '{step.name}'")
            run_stage(ep, step, impls[step.name])
            i += 1
        ep.state = "published"
        log(ep, "published")
        store.save(ep)
        return ep


def runnable(ep: Episode) -> bool:
    return not (ep.state.startswith("awaiting_") or ep.state in ("failed", "published"))


def run_all(impls: dict[str, StageFn], checks: list[CheckFn] | None = None) -> dict[str, str]:
    """Advance every runnable episode; one failure does not stop the others."""
    results = {}
    for slug in store.all_slugs():
        ep = store.load(slug)
        if not runnable(ep):
            results[slug] = f"skipped ({ep.state})"
            continue
        try:
            results[slug] = run_episode(slug, impls, checks).state
        except (StageFailed, store.EpisodeError) as e:
            results[slug] = f"failed: {e}"
        except Exception as e:  # keep the batch going and say what broke
            results[slug] = f"failed: {type(e).__name__}: {e}\n{traceback.format_exc(limit=1)}"
    return results
