from typing import Optional

import questionary
import typer
from rich.console import Console

from flask_new.scaffold import ProjectExistsError, scaffold

app = typer.Typer(add_completion=False, no_args_is_help=False)
console = Console(legacy_windows=False)


@app.command()
def main(
    project_name: Optional[str] = typer.Argument(
        None, help="Name of the project to create."
    ),
    db: bool = typer.Option(
        False, "--db/--no-db", help="Include SQLAlchemy setup.", show_default=False
    ),
) -> None:
    """Scaffold a new Flask project using the modular blueprint architecture."""
    name = project_name or questionary.text(
        "Project name:", validate=lambda v: len(v.strip()) > 0
    ).ask()
    if name is None:
        raise typer.Exit(code=1)
    name = name.strip()

    use_db = db
    if not _flag_was_passed():
        use_db = questionary.select(
            "Use SQLAlchemy?", choices=["Yes", "No"]
        ).ask() == "Yes"

    with console.status(f"[yellow]Scaffolding {name}..."):
        try:
            dest = scaffold(name, use_db)
        except ProjectExistsError as err:
            console.print(f"[bold red]x[/] {err}")
            raise typer.Exit(code=1)

    console.print(f"[bold green]OK[/] Project [bold]{name}[/] created")
    console.print()
    console.print(f"[dim]cd {name}[/]")
    console.print("[dim]python -m venv venv && source venv/bin/activate[/]")
    console.print("[dim]pip install -r requirements.txt[/]")
    console.print("[dim]python src/main.py[/]")


def _flag_was_passed() -> bool:
    import sys

    return any(arg in ("--db", "--no-db") for arg in sys.argv[1:])


if __name__ == "__main__":
    app()
