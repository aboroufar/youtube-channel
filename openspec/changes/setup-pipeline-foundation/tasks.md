# Tasks

## 1. Project setup

- [x] 1.1 Create `pyproject.toml` (Python 3.12, typer, pydantic, httpx, pytest), `src/ytp/__init__.py`, `.gitignore` (episodes media, .env) and `.env.example`; verify `pip install -e . && ytp --help` works
- [ ] 1.2 `git init`, first commit; verify `git status` is clean

## 2. Episode store and schemas

- [ ] 2.1 Implement `ytp/schemas.py` (Episode, FactSheet, Script, Timings, Metadata, PublishResult) and `ytp/store.py` (create, load, atomic save, lock); verify unit tests for atomic save and stale lock pass
- [ ] 2.2 Implement `ytp new` with slug generation and duplicate refusal; verify tests for both scenarios in specs/episode-pipeline

## 3. Runner

- [ ] 3.1 Implement the runner with the `STAGES` list, skip-if-done, temp-dir-then-rename outputs, failure recording; verify tests with fake stages cover resume, failure and `--from`
- [ ] 3.2 Implement `ytp run <slug>`, `ytp run --all` and `ytp status`; verify the batch test where one of three fake episodes fails

## 4. Review gates

- [ ] 4.1 Implement gate states, REVIEW.md writer, `ytp approve` and `ytp reject --note`; verify tests for every scenario in specs/review-gates
- [ ] 4.2 Implement the webhook notifier (non-fatal); verify with a local test HTTP server returning 200 and 500

## 5. Providers, sample and scheduling

- [ ] 5.1 Add `ytp/providers/` base Protocols and a fake-provider registry chosen by `YTP_PROVIDERS=fake`; verify `ytp run` on a new episode with fake stages reaches the script gate
- [ ] 5.2 Add the sample episode fixture `episodes/sample-aws-us-east-1-2025-10/` (episode.json only) and `docs/scheduling.md` with crontab and launchd examples; verify the documented cron line runs `ytp run --all` by hand
- [ ] 5.3 End-to-end: on the sample episode with fake providers, run new → run → approve → run → approve → run; verify the state ends `published` and every file in the layout exists
