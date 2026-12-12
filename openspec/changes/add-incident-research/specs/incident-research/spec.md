# Spec Delta

## Purpose

Produces a sourced fact sheet for one incident, so the script and every on-screen claim rest on checkable public evidence.

## ADDED Requirements

### Requirement: Sourced fact sheet
The research stage SHALL write `research/factsheet.json` with one incident entry per incident in the episode, each holding a summary, timestamped timeline, root cause, impact (services, regions, duration, money or users where public) and an impact score, plus a shared source list. Every timeline event and impact figure SHALL reference at least one source id.

#### Scenario: Successful research
- **WHEN** research runs on episode `aws-us-east-1-2025-10`
- **THEN** factsheet.json validates against its schema and no fact lacks a source id

### Requirement: Source priority
Sources SHALL be ranked official postmortem or status page first, then engineering blogs by the affected company, then established news outlets. Each source SHALL record URL, title, publisher, kind and access date.

#### Scenario: Official postmortem exists
- **WHEN** the provider published a post-event summary
- **THEN** it is in the source list with kind `official`

### Requirement: Mark weak facts
A fact backed by only one non-official source SHALL be flagged `confidence: low`, and conflicting figures across sources SHALL be recorded as a conflict listing both values.

#### Scenario: Conflicting outage duration
- **WHEN** two sources give different durations
- **THEN** factsheet.json lists both under `conflicts` with their source ids

### Requirement: Refuse thin research
For each incident the stage SHALL require at least 3 sources including one `official` or established-news source. A deep dive that fails this SHALL fail the stage. A countdown SHALL drop failing incidents and fail only if fewer than 5 remain.

#### Scenario: Countdown with weak items
- **WHEN** 3 of 10 countdown incidents lack sources
- **THEN** they are dropped, listed in REVIEW.md, and the fact sheet keeps 7 incidents

#### Scenario: Obscure incident
- **WHEN** only forum posts are found
- **THEN** the stage fails with "insufficient sources" and the episode state is `failed`
