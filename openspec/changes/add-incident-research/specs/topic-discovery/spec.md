# Spec Delta

## Purpose

Keeps a ranked backlog of real, major incidents worth a video, so the pipeline always has a next topic without manual searching.

## ADDED Requirements

### Requirement: Refresh the backlog
`ytp topics refresh` SHALL add candidate incidents to `topics.yaml`, each with title, date, category (cloud outage, security breach, software failure, infrastructure), a one-line why-it-matters, an impact score from 1 to 10 and at least one source URL.

#### Scenario: Refresh adds candidates
- **WHEN** the user runs `ytp topics refresh`
- **THEN** `topics.yaml` gains new candidates with all fields filled

### Requirement: Countdown themes
Refresh SHALL also propose countdown themes: a title, 5–10 member incidents with dates and sources, and a theme impact score. An incident SHALL be allowed both as a single candidate and as a countdown member.

#### Scenario: Theme proposed
- **WHEN** refresh runs
- **THEN** `topics.yaml` may contain a candidate with `kind: countdown` and 5–10 members, each with a source URL

### Requirement: No duplicate topics
A candidate SHALL NOT be added if it describes the same incident as an existing candidate or episode.

#### Scenario: Same incident, different wording
- **WHEN** refresh finds "AWS DynamoDB DNS outage Oct 2025" and episode `aws-us-east-1-2025-10` exists
- **THEN** the candidate is not added

### Requirement: Pick the next topic
`ytp topics pick` SHALL create an episode from the highest-scoring unused candidate, with format `deep_dive` or `countdown` taken from the candidate kind, and mark it used. `ytp topics pick --id <id>` SHALL pick a specific one.

#### Scenario: Empty backlog
- **WHEN** no unused candidates remain
- **THEN** the command fails with a message to run refresh, and no episode is created
