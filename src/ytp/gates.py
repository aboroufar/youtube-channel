"""REVIEW.md for the human gates, and approve or reject."""
import json
from pathlib import Path

from . import runner, store
from .schemas import Episode


def _json(p: Path) -> dict:
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return {}


def _script_section(d: Path) -> list[str]:
    script, facts = _json(d / "script" / "script.json"), _json(d / "research" / "factsheet.json")
    urls = {s.get("id"): s.get("url") for s in facts.get("sources", [])}
    out = ["## Check", "", "- Is every claim true and supported by its sources?",
           "- Does the hook land in the first 15 seconds? Does it sound like a person talking?", "",
           "## Narration", ""]
    for sc in script.get("scenes", []):
        out.append(f"**{sc.get('id', '?')}**: {sc.get('narration', '')}")
        for c in sc.get("claims", []):
            refs = ", ".join(urls.get(i, f"unknown source {i}") for i in c.get("source_ids", [])) or "NO SOURCE"
            out.append(f"  - claim: {c.get('text', '')} ({refs})")
        out.append("")
    warnings = script.get("warnings", [])
    out += ["## Fact-check warnings", ""] + ([f"- {w}" for w in warnings] or ["- none"]) + [""]
    out += ["## Files", "", f"- {d / 'research' / 'factsheet.json'}", f"- {d / 'script' / 'script.json'}"]
    return out


def _final_section(ep: Episode, d: Path) -> list[str]:
    meta = _json(d / "package" / "metadata.json")
    verdict = "ready" if ep.ready else "NOT READY: major findings remain after automatic revisions"
    out = ["## Quality review", "", f"Verdict: **{verdict}**", ""]
    out += [f"- {'MAJOR' if f.get('major') else 'minor'} ({f.get('stage')}): {f.get('note')}" for f in ep.qa_findings] or ["- no findings"]
    out += ["", "## Check", "", "- Watch the whole video with sound before approving.",
            f"- Title: {meta.get('title', '(not set)')}", "", "## Files", ""]
    out += [f"- {d / p}" for p in ("render/final.mp4", "render/short.mp4", "render/captions.srt",
                                   "package/thumbnail.png", "package/metadata.json")]
    return out


def write_review(ep: Episode, gate: str) -> None:
    d = store.folder(ep.slug)
    lines = [f"# Review: {ep.topic}", "", f"Gate: **{gate}**. Approve with `ytp approve {ep.slug}` "
             f"or reject with `ytp reject {ep.slug} --note \"...\"`.", ""]
    lines += _script_section(d) if gate == "script" else _final_section(ep, d)
    (d / "REVIEW.md").write_text("\n".join(lines) + "\n")


class GateError(Exception):
    pass


def _waiting_gate(ep: Episode) -> str:
    if not (ep.state.startswith("awaiting_") and ep.state.endswith("_review")):
        raise GateError(f"{ep.slug} is not waiting at a gate (state: {ep.state}); nothing changed")
    return ep.state.removeprefix("awaiting_").removesuffix("_review")


def approve(slug: str) -> Episode:
    with store.lock(slug):
        ep = store.load(slug)
        gate = _waiting_gate(ep)
        ep.done[f"gate:{gate}"] = True
        ep.state = "queued"
        runner.log(ep, "approved", text=gate)
        store.save(ep)
        return ep


def reject(slug: str, note: str) -> Episode:
    """Send the episode back to the stage before the gate, carrying the reviewer's note."""
    with store.lock(slug):
        ep = store.load(slug)
        gate = _waiting_gate(ep)
        stage = runner.stage_before(gate)
        ep.notes[stage] = note
        runner.reset_from(ep, stage)
        ep.revisions.pop(gate, None)
        ep.ready = None
        ep.state = "queued"
        runner.log(ep, "rejected", stage, note)
        store.save(ep)
        return ep
