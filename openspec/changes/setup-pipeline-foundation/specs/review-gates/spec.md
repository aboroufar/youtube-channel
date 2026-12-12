# Spec Delta

## Purpose

Makes the pipeline stop for a human decision at the points where an error would be public or costly, so real-incident videos are checked before upload.

## ADDED Requirements

### Requirement: Pause at script and final review
The pipeline SHALL pause after the script stage (state `awaiting_script_review`) and after the package stage (state `awaiting_final_review`), and SHALL NOT run later stages until approved.

#### Scenario: Gate blocks upload
- **WHEN** an episode is in `awaiting_final_review`
- **THEN** `ytp run` does not run the publish stage

### Requirement: Review summary file
On reaching a gate, the system SHALL write `episodes/<slug>/REVIEW.md` listing what to check and the paths of the files to review.

#### Scenario: Script gate summary
- **WHEN** the script gate is reached
- **THEN** REVIEW.md includes the full narration, each claim with its source URLs, and any fact-check warnings

### Requirement: Approve or reject with a note
`ytp approve <slug>` SHALL release the current gate. `ytp reject <slug> --note "<text>"` SHALL send the episode back to the stage before the gate, with the note stored for that stage to use on its next run.

#### Scenario: Rejected script
- **WHEN** the user rejects the script with note "timeline is wrong at 7:30 UTC"
- **THEN** the script stage re-runs on the next `ytp run` and receives that note

#### Scenario: Approve when not at a gate
- **WHEN** the user approves an episode that is not waiting at a gate
- **THEN** the command fails with a clear message and nothing changes

### Requirement: Quality review before the final gate
Before the final gate, an automated review SHALL check the episode against `channel/production-standard.md`: robotic or exaggerated narration, repetitive or static visuals, inconsistent characters, text in generated art, unnatural transitions, pacing, effect overuse, audio mix. Any major issue SHALL send the episode back to the responsible stage with the finding as a revision note, up to 2 times, before a human sees it.

#### Scenario: Static visuals found
- **WHEN** the review finds one picture held on screen for more than 8 seconds without a cut
- **THEN** the render stage re-runs with that finding and the episode does not reach the final gate until it passes or 2 revisions are used

#### Scenario: Technically complete is not approved
- **WHEN** every stage succeeded but the review reports a major issue
- **THEN** the episode is not marked ready for final review

### Requirement: Notify on gate
When `YTP_NOTIFY_WEBHOOK` is set, the system SHALL post one message with the episode slug, gate name and REVIEW.md path when a gate is reached or a stage fails. A notification failure SHALL NOT fail the pipeline.

#### Scenario: Webhook down
- **WHEN** the webhook returns an error
- **THEN** the episode still reaches its gate state and the notification error is logged
