# Tasks

## 1. LLM provider

- [ ] 1.1 Implement `providers/llm_anthropic.py` (messages with web search and fetch tools, structured JSON output, token and cost logging) and a fake LLM returning fixture JSON; verify a unit test with the fake and one manual live call
- [ ] 1.2 Add `docs/providers.md` section for `ANTHROPIC_API_KEY`; verify `.env.example` lists it

## 2. Research stage

- [ ] 2.1 Write the research prompt and `stages/research.py` producing `FactSheet`; verify against the fake provider that factsheet.json validates
- [ ] 2.2 Add code checks (source ids resolve, URLs return 200, source kind counts, low-confidence flags) with a single retry on failure; verify tests for every deep-dive scenario in specs/incident-research

- [ ] 2.3 Add countdown research (parallel calls per incident, merge, dedupe sources, drop weak items, minimum 5); verify the countdown-with-weak-items test with the fake provider

## 3. Topic backlog

- [ ] 3.1 Implement `topics.yaml` model, `ytp topics refresh` and LLM dedupe; verify the duplicate-incident and countdown-theme tests pass
- [ ] 3.2 Implement `ytp topics pick` and `--id`; verify the empty-backlog test and that a picked topic becomes an episode in state `proposed`
- [ ] 3.3 Add the daily cron line `ytp topics refresh` to `docs/scheduling.md`; verify it runs by hand

## 4. End to end

- [ ] 4.1 Run research live on the sample episode (AWS us-east-1, 20 Oct 2025); verify factsheet.json cites the AWS post-event summary, has ≥3 sources and every fact has a source id, then commit it as the sample fixture
- [ ] 4.2 Run research live on one countdown theme from `ytp topics refresh`; verify ≥5 incidents survive with sources
