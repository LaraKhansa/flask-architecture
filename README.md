# flask-architecture

A modular, auto-registering nested blueprints architecture for scalable Flask apps, where adding a feature just means creating a folder, with no manual wiring. See [SKILL.md](SKILL.md) for the full architecture spec and conventions.

It ships in two forms that work together:

- **`flask-new` CLI**: scaffolds a fresh project laid out to this architecture.
- **Agent skill**: a Claude skill an AI agent follows to build features on that project by the same rules.

The typical flow: scaffold a new project with the CLI, then let an agent extend it using the skill.

---

## `flask-new` CLI

A command-line scaffolder that generates a new project already wired to this architecture.

### Install

Clone the repo first:

```bash
git clone git@github.com:Ali-Homany/flask-architecture-skill.git
cd flask-architecture-skill
```

Install the library (better in a virtualenv)

```bash
pip install .
```

Requires Python 3.9+.

### Usage

```bash
flask-new my-app --db      # scaffold with SQLAlchemy set up
flask-new my-app --no-db   # scaffold without a database
flask-new my-app           # prompts you: use SQLAlchemy? (Yes/No)
flask-new                  # prompts for project name too
```


### What you get

```
my-app/
├── src/
│   ├── main.py                          # Entry point
│   ├── app/                             # Root blueprint + features go here
│   ├── db/                              # Only if --db: SQLAlchemy + Migrate setup
│   ├── utils/
│   │   ├── paths.py                     # Centralized, env-overridable paths
│   │   └── blueprints_autoregister.py   # Recursively registers every feature blueprint
│   ├── templates/
│   └── static/
├── .env
└── requirements.txt
```

Adding a new feature afterward is just: create a folder under `src/app/`, give it an `app/__init__.py` with a `create_app() -> Blueprint`, restart the app. No manual wiring; see [SKILL.md](SKILL.md) for the full convention.

---

## Agent skill

Once a project is scaffolded, the skill lets an AI agent keep building on it. It lives in [SKILL.md](SKILL.md) and teaches the conventions: recursive blueprint auto-registration, self-contained features, centralized paths/logging, and a single shared `db` instance.

The skill can be used also to help you restructure your project, if you already have one that needs refactoring.

Drop this folder into your skills directory:

```
<your-skills-dir>/flask-architecture/SKILL.md
```

## Fork it

Fork the repo, edit `SKILL.md`, keep the frontmatter `name` and `description`, push.
