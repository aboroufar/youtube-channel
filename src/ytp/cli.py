import typer

app = typer.Typer(help="YouTube incident-explainer production pipeline.", no_args_is_help=True)


@app.callback()
def main() -> None:
    """Create episodes, run the pipeline, and review them at the gates."""
