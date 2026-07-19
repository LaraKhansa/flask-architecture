import shutil
from importlib import resources
from pathlib import Path


class ProjectExistsError(Exception):
    pass


def scaffold(name: str, db: bool, dest_parent: Path | None = None) -> Path:
    """Copy the base (and optionally db) template into a new project directory."""
    dest_parent = dest_parent or Path.cwd()
    dest = dest_parent / name

    if dest.exists():
        raise ProjectExistsError(f'Directory "{name}" already exists')

    templates_root = resources.files("flask_new") / "templates"

    shutil.copytree(templates_root / "base", dest)

    if db:
        shutil.copytree(templates_root / "db", dest, dirs_exist_ok=True)

    return dest
