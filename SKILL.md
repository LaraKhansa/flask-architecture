---
name: flask-architecture
description: Convention-driven scaffold and rules for building scalable Flask apps with recursive blueprint auto-registration, where adding a feature means creating a folder with no manual wiring. Use when starting a new Flask project, restructuring an existing Flask app into modular self-contained features, or adding a feature or blueprint that should register itself automatically.
---

# Flask Modular Blueprint Architecture

A scalable, convention-driven Flask project structure based on recursive blueprint auto-registration. Adding a feature requires only creating a folder, no manual wiring needed.

---

## Project Structure

```
project/
├── src/
│   ├── main.py                          # Entry point: creates Flask app, registers blueprints
│   ├── app/
│   │   ├── __init__.py                  # Root blueprint factory (create_app)
│   │   ├── feature_a/                   # Self-contained feature
│   │   │   ├── app/
│   │   │   │   ├── __init__.py          # Feature blueprint factory (create_app)
│   │   │   │   ├── routes_one.py        # Sub-blueprint (exports: app = Blueprint(...))
│   │   │   │   └── routes_two.py        # Sub-blueprint (exports: app = Blueprint(...))
│   │   │   ├── templates/               # Feature-specific templates
│   │   │   └── static/                  # Feature-specific static files
│   │   └── feature_b/
│   │       └── app/
│   │           ├── __init__.py
│   │           └── routes.py
│   ├── db/
│   │   ├── __init__.py
│   │   ├── db_init.py                   # db + Migrate setup
│   │   ├── models.py                    # ORM models
│   │   └── db_utils.py                  # CRUD helpers
│   ├── utils/
│   │   ├── logger.py                    # Centralized logging
│   │   ├── paths.py                     # Centralized path management
│   │   └── blueprints_autoregister.py  # Auto-registration engine
│   ├── templates/                       # Root-level templates
│   └── static/                          # Root-level static files
├── migrations/
├── .env
└── requirements.txt
```

**Rules:**
- Features go in `src/app/<feature_name>/`
- Every feature exposes its blueprint via `app/__init__.py` → `create_app() → Blueprint`
- Every sub-module in a feature's `app/` folder exposes `app = Blueprint(...)` at module level
- Folders starting with `_` are ignored by the auto-registrar
- Features never import from each other, only from `db/` and `utils/`

---

## Core Files

### `src/utils/blueprints_autoregister.py`

The engine that makes everything else work. Copy this verbatim into every new project.

```python
import os
from pathlib import Path
from importlib import import_module
from flask import Blueprint
from utils.logger import logger


def get_caller_info(app: Blueprint) -> tuple:
    module_name = app.import_name
    directory = Path(app.root_path)
    return module_name, directory


def register_blueprints(app: Blueprint, caller_dir: str = None, caller_name: str = None) -> None:
    """
    Recursively discovers and registers all blueprints under caller_dir.

    Convention:
    - A .py file must export: app = Blueprint(...)
    - A subfolder must have app/__init__.py exporting: create_app() -> Blueprint
    """
    if caller_dir is None or caller_name is None:
        caller_name, caller_dir = get_caller_info(app)
    logger.info(f"Registering blueprints at {caller_dir} for {caller_name}")

    for file in os.listdir(caller_dir):
        if file.endswith('.py') and file != '__init__.py':
            module_name = caller_name + '.' + file[:-3]
            module = import_module(module_name, package=caller_name)
            try:
                blueprint = module.app
                if not isinstance(blueprint, Blueprint):
                    raise ImportError('app object is not a Blueprint')
            except (ImportError, AttributeError):
                logger.error(f"Blueprint not found in module {module_name}")
                continue
            app.register_blueprint(blueprint)

        elif os.path.isdir(os.path.join(caller_dir, file)) and not file.startswith('_'):
            folder = caller_name + '.' + file
            try:
                module = import_module(folder + '.app', package=caller_name)
                blueprint = module.create_app()
                if not isinstance(blueprint, Blueprint):
                    raise AttributeError('create_app did not return a Blueprint')
                register_blueprints(blueprint, Path(module.__file__).parent, module.__name__)
                app.register_blueprint(blueprint)
            except (ImportError, AttributeError):
                logger.error(f"Blueprint not found in subapp {folder}")
                continue
```

---

### `src/app/__init__.py`: Root Blueprint Factory

```python
from pathlib import Path
from flask import Blueprint, render_template


def create_app() -> Blueprint:
    app = Blueprint(
        'index',
        __name__,
        template_folder=str(Path(__file__).parent.parent / 'templates'),
        static_folder=str(Path(__file__).parent.parent / 'static')
    )

    @app.route('/')
    def index():
        return render_template('index.html')

    return app
```

---

### `src/app/<feature>/app/__init__.py`: Feature Blueprint Factory

```python
from pathlib import Path
from flask import Blueprint, render_template


def create_app() -> Blueprint:
    app = Blueprint(
        'feature_name',
        __name__,
        url_prefix='/feature-name',
        template_folder=str(Path(__file__).parent.parent / 'templates'),
        static_folder=str(Path(__file__).parent.parent / 'static')
    )

    @app.route('/')
    def index():
        return render_template('feature_name/index.html')

    return app
```

---

### `src/app/<feature>/app/some_routes.py`: Sub-Blueprint Module

```python
from flask import Blueprint, render_template, request, jsonify

# Prefix is RELATIVE to the feature blueprint (which already has '/feature-name').
# Flask concatenates nested prefixes, so use '/section', not '/feature-name/section',
# or the path becomes '/feature-name/feature-name/section'.
app = Blueprint('feature_some_routes', __name__, url_prefix='/section')


@app.route('/')
def index():
    return render_template('feature_name/section.html')


@app.route('/data', methods=['POST'])
def handle_data():
    data = request.json
    return jsonify({'status': 'ok'})
```

> The module-level `app = Blueprint(...)` is what `blueprints_autoregister.py` looks for.

---

### `src/main.py`: Entry Point

```python
import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()

from flask import Flask
from app import create_app
from db.db_init import connect_app_db
from utils.blueprints_autoregister import register_blueprints
from utils.paths import db_path


flask_app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(__file__), 'templates'),
    static_folder=os.path.join(os.path.dirname(__file__), 'static')
)
flask_app.secret_key = os.getenv('FLASK_SECRET_KEY')

# Register all blueprints automatically
root_blueprint = create_app()
register_blueprints(
    root_blueprint,
    caller_dir=Path(__file__).parent / 'app',
    caller_name='app'
)
flask_app.register_blueprint(root_blueprint)

# Connect database
flask_app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
connect_app_db(flask_app)


if __name__ == '__main__':
    flask_app.run(debug=True)
```

---

### `src/db/db_init.py`

```python
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy(engine_options={'pool_pre_ping': True})


def connect_app_db(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()
        Migrate(app, db)
```

Import `db` from this module everywhere. Never re-instantiate it.

---

### `src/utils/paths.py`

```python
import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()

BASE_DIR = Path(__file__).parent.parent.resolve()

# Override with env var for production (e.g. persistent disk on a cloud host)
DISK_DIR = Path(os.getenv("DISKDIR", BASE_DIR / "disk")).resolve()
DISK_DIR.mkdir(exist_ok=True)

DB_DIR = DISK_DIR / "db"
DB_DIR.mkdir(exist_ok=True)
db_path = DB_DIR / "db.sqlite3"

UPLOADS_DIR = DISK_DIR / "uploads"
UPLOADS_DIR.mkdir(exist_ok=True)
```

Add new paths here. Never hardcode paths elsewhere in the codebase.

---

### `src/utils/logger.py`

```python
import os
import logging

LOG_LEVEL = os.getenv("LOG_LEVEL", "info").upper()

logger = logging.getLogger("app")
logger.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))

handler = logging.StreamHandler()
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(name)s:%(funcName)s:%(lineno)d - %(message)s"
)
handler.setFormatter(formatter)
logger.addHandler(handler)
```

Import `logger` from here in every module. Never call `logging.getLogger` directly.

---

## How to Add a New Feature

1. Create `src/app/my_feature/`
2. Create `src/app/my_feature/app/__init__.py` with a `create_app() -> Blueprint` function
3. Optionally add sub-blueprint modules as `.py` files in `src/app/my_feature/app/`, each exporting `app = Blueprint(...)`
4. Add `src/app/my_feature/templates/` and `src/app/my_feature/static/` as needed
5. Restart the app, the feature is automatically registered

No changes to `main.py` or any other file.

---

## Key Rules

| Rule | Why |
|---|---|
| Features only import from `db/` and `utils/` | Prevents circular imports and tight coupling |
| Every sub-blueprint module exports `app = Blueprint(...)` at module level | Required by auto-registrar |
| Every feature folder has `app/__init__.py` with `create_app()` | Required by auto-registrar for subapp discovery |
| Folders starting with `_` are skipped | Use `_helpers/` or `_internal/` for non-route code inside a feature |
| All paths come from `utils/paths.py` | Single source of truth, env-overridable |
| All logging uses `utils/logger.py` | Consistent format, level controlled via `.env` |
| `db` is imported from `db/db_init.py`, never re-created | SQLAlchemy requires a single instance per app |

---

## Minimal `requirements.txt`

```
flask
flask-sqlalchemy
flask-migrate
python-dotenv
```
