# Proposal

## Why

The episode tells a real incident, and anything said or shown as fact must be true and sourced. Version 1's narration, callouts, counters, title and thumbnail were written by hand and checked only by me. The current script also opens with "they got a message… just one word". That is dramatization of a remote defrost command, and it must never read as a documented hacker message. Store counts and temperatures also differ between outlets. A dedicated agent has to verify every claim across everything the viewer sees and hears.

## What Changes

- A **Fact-Checking Agent** that extracts every claim from four places:
  - the voiced narration (from a transcript of the final audio, not the script)
  - on-screen callouts and counters
  - the title, thumbnail text and description
  - image checklists that depict events
- Each claim is labelled **documented**, **reported** (single or conflicting sources), **inference** or **dramatization**, and mapped to fact-sheet sources.
- Rules: documented claims need a source. Conflicting figures are hedged ("around 700"). Dramatizations must be framed so they can't be taken as fact. Attribution, motive and specific hacker words are never stated without evidence.
- A claims report with references in REVIEW.md and the video description. Unsupported claims block the final gate.

Out of scope: legal review, defamation advice, live fact updates after publishing.

## Capabilities

### New Capabilities
- `fact-checking`: verifying every factual statement across audio, screen and packaging, separating documented fact from storytelling, and keeping references.

### Modified Capabilities
- None. It adds a stricter check after the existing script-stage fact check in add-script-writing.

## Impact

- New: `ytp/stages/factcheck.py`, `review/claims.json`.
- Needs a speech-to-text provider for the final narration transcript.
- Runs at the script gate (on script text) and again before the final gate (on rendered audio and packaging).
