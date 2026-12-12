# Spec Delta

## Purpose

Owns the lifecycle of one video episode on disk and runs the production stages in order, so a topic becomes a video through resumable, inspectable steps.

## ADDED Requirements

### Requirement: Create an episode from a topic
The system SHALL create an episode folder with a unique slug and an `episode.json` in state `proposed`, holding the topic and its format (`deep_dive` by default, or `countdown`), when given a topic string.

#### Scenario: New topic
- **WHEN** the user runs `ytp new "AWS us-east-1 outage October 2025"`
- **THEN** `episodes/<slug>/episode.json` exists with the topic, format `deep_dive`, state `proposed` and a creation timestamp

#### Scenario: Countdown episode
- **WHEN** the user runs `ytp new "10 outages that broke the internet" --format countdown`
- **THEN** episode.json has format `countdown`

#### Scenario: Duplicate slug
- **WHEN** an episode with the same slug already exists
- **THEN** the system refuses and leaves the existing episode unchanged

### Requirement: Run stages in fixed order
The system SHALL run stages in the order research, script, voiceover, render, package, publish, and each stage SHALL only start when the previous stage finished and any gate before it is approved.

#### Scenario: Advance until a gate
- **WHEN** the user runs `ytp run <slug>` on a `proposed` episode
- **THEN** research and script run, and the episode stops in state `awaiting_script_review`

### Requirement: Resume without repeating finished work
A stage that already finished SHALL be skipped on later runs, unless the user forces it to run again.

#### Scenario: Crash mid-pipeline
- **WHEN** voiceover failed and the user runs `ytp run <slug>` again
- **THEN** research and script are not re-run and voiceover starts again

#### Scenario: Forced re-run
- **WHEN** the user runs `ytp run <slug> --from script`
- **THEN** script and every later stage are marked not done and run again

### Requirement: Record failures
A failing stage SHALL leave the episode in state `failed` with the stage name, error message and time in its history, and SHALL NOT change files from earlier stages.

#### Scenario: Provider error
- **WHEN** an external API returns an error during a stage
- **THEN** `ytp status <slug>` shows `failed` at that stage with the error text

### Requirement: Batch run
`ytp run --all` SHALL advance every episode that is not waiting at a gate, failed or published, and one episode's failure SHALL NOT stop the others.

#### Scenario: One episode fails
- **WHEN** a batch run has three episodes and the second fails
- **THEN** the first and third still advance and the command exits non-zero with a summary
