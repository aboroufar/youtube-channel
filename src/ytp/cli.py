from enum import Enum

import typer

from . import gates, runner, store, stages

app = typer.Typer(help="YouTube incident-explainer production pipeline.", no_args_is_help=True)


class Format(str, Enum):
    deep_dive = "deep_dive"
    countdown = "countdown"


def fail(msg: str) -> None:
    typer.echo(msg, err=True)
    raise typer.Exit(1)


@app.callback()
def main() -> None:
    """Create episodes, run the pipeline, and review them at the gates."""


@app.command()
def new(topic: str, format: Format = typer.Option(Format.deep_dive, "--format", help="deep_dive or countdown"),
        slug: str = typer.Option(None, help="Folder name; derived from the topic if omitted")) -> None:
    """Create an episode from a topic."""
    try:
        ep = store.create(topic, format.value, slug)
    except store.EpisodeError as e:
        fail(str(e))
    typer.echo(f"created {ep.slug} ({ep.format}) in {store.folder(ep.slug)}")


@app.command()
def run(slug: str = typer.Argument(None, help="Episode to advance"),
        all: bool = typer.Option(False, "--all", help="Advance every episode that is not waiting, failed or published"),
        from_: str = typer.Option(None, "--from", help="Re-run this stage and everything after it")) -> None:
    """Advance an episode until it reaches a review gate, fails, or is published."""
    if all == bool(slug):
        fail("give one episode slug, or --all")
    impls, checks = stages.implementations(), stages.checks()
    if all:
        results = runner.run_all(impls, checks)
        for s, r in results.items():
            typer.echo(f"{s}: {r}")
        if any(r.startswith("failed") for r in results.values()):
            raise typer.Exit(1)
        return
    if from_ and from_ not in [runner.key(s) for s in runner.STEPS]:
        fail(f"unknown stage '{from_}'")
    try:
        ep = runner.run_episode(slug, impls, checks, frm=from_)
    except (runner.StageFailed, store.EpisodeError) as e:
        fail(f"{slug}: {e}")
    typer.echo(f"{slug}: {ep.state}")


@app.command()
def status(slug: str = typer.Argument(None, help="Episode to show; all episodes if omitted")) -> None:
    """Show where episodes are in the pipeline."""
    if not slug:
        for s in store.all_slugs():
            ep = store.load(s)
            typer.echo(f"{s}: {ep.state}")
        return
    try:
        ep = store.load(slug)
    except store.EpisodeError as e:
        fail(str(e))
    typer.echo(f"{ep.slug}: {ep.state} ({ep.format}) - {ep.topic}")
    done = [runner.key(s) for s in runner.STEPS if ep.done.get(runner.key(s))]
    typer.echo(f"done: {', '.join(done) or 'nothing yet'}")
    if ep.state == "failed":
        f = next(e for e in reversed(ep.history) if e.kind == "failed")
        typer.echo(f"failed at {f.stage} ({f.at}): {f.text}")
    if ep.ready is not None:
        typer.echo(f"quality review: {'ready' if ep.ready else 'NOT ready'}")


@app.command()
def approve(slug: str) -> None:
    """Release the gate the episode is waiting at."""
    try:
        ep = gates.approve(slug)
    except (gates.GateError, store.EpisodeError) as e:
        fail(str(e))
    typer.echo(f"{slug}: approved, run `ytp run {slug}` to continue")


@app.command()
def reject(slug: str, note: str = typer.Option(..., "--note", help="What to fix; the stage receives it on its next run")) -> None:
    """Send the episode back to the stage before the gate with a note."""
    try:
        ep = gates.reject(slug, note)
    except (gates.GateError, store.EpisodeError) as e:
        fail(str(e))
    stage = next(e.stage for e in reversed(ep.history) if e.kind == "rejected")
    typer.echo(f"{slug}: sent back to {stage}")
