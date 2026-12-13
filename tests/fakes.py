"""Fake stages for runner tests: each writes one marker file and counts its calls."""
import json

from ytp.runner import STEPS, Stage

calls: dict[str, int] = {}
notes: dict[str, list] = {}


def make(fail_once: set[str] = frozenset(), fail_always: set[str] = frozenset()):
    calls.clear()
    notes.clear()
    failed = set()

    def stage(name):
        def fn(ep, out, note):
            calls[name] = calls.get(name, 0) + 1
            notes.setdefault(name, []).append(note)
            (out / "partial.txt").write_text("half written")
            if name in fail_always or (name in fail_once and name not in failed):
                failed.add(name)
                raise RuntimeError(f"{name} provider error")
            (out / f"{name}.json").write_text(json.dumps({"stage": name}))
        return fn

    return {s.name: stage(s.name) for s in STEPS if isinstance(s, Stage)}
