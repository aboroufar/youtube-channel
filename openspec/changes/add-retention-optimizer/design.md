# Design

## Context

The emotion map (add-emotion-engine), shot plan and sound cues (add-story-director) contain everything needed to model rhythm before rendering. See proposal.md for why.

## Goals / Non-Goals

**Goals:** catch flat or slow stretches early, with concrete fixes; improve with real data.

**Non-Goals:** clickbait tactics; changing facts to raise retention.

## Decisions

**Signals from plan data first.** New information comes from the fact-checker's claim locations. Visual change comes from cut points and effects. Intensity comes from the emotion map. Audio comes from sound cues and silence. Analysing the plan is free and fast, so it runs before any rendering; a second pass runs on the render to confirm.

**Rules first, model second.** Deterministic rules flag hooks, dead zones and late payoffs. An LLM pass proposes the fix wording and checks predictability (whether the next beat is obvious). Rules keep it consistent; the model keeps it creative.

**Real data loop.** Uses the `yt-retention` skill's CSV format. Lessons are stored as simple patterns, for example "map-only shot over 6 s at the end loses 8%", and loaded into the rules as extra checks.

## Risks / Trade-offs

- [Optimizing toward sensationalism] → fixes may never change facts or add unsupported claims; the fact-checker re-runs after any script fix.
- [Short episodes give few data points] → lessons need the pattern seen in 3 or more episodes before they become rules.
