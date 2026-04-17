# python-template-project

A [Copier](https://copier.readthedocs.io/) template for scaffolding Python HTTP services. The generated project uses only the Python standard library at runtime — no frameworks, no routers, no dependency injection — just `http.server`, the `logging` module, and environment-based configuration. The goal is a minimal, production-ready starting point with structured JSON logging (and a colorized dev mode), environment variable configuration with sensible defaults, and zero external runtime dependencies to keep installs fast and upgrades painless.

Development tooling is opinionated: [`uv`](https://docs.astral.sh/uv/) for package management, [`ruff`](https://docs.astral.sh/ruff/) for lint and format, [`mypy`](https://mypy-lang.org/) (strict) for type checking, and [`pytest`](https://docs.pytest.org/) for tests. All four are dev-only and never leak into the installed package.

## Prerequisites

- [Copier](https://copier.readthedocs.io/) v9+
- [uv](https://docs.astral.sh/uv/) (installs and manages Python itself)

## Usage

```sh
copier copy git@github.com:sweater-ventures/python-template-project my-service
cd my-service
uv sync
uv run my-service
```

Copier will prompt you for:

| Variable       | Description                         | Example                       |
| -------------- | ----------------------------------- | ----------------------------- |
| `project_name` | Name of your service (CLI-friendly) | `my-service`                  |
| `project_slug` | Python package name (snake_case)    | `my_service`                  |
| `description`  | Short project description           | `User authentication service` |

`project_slug` defaults to `project_name` with dashes replaced by underscores.

## What You Get

```
my-service/
├── .gitignore
├── .python-version                 # pinned Python version (read by uv)
├── pyproject.toml                  # PEP 621 metadata, zero runtime deps, dev tooling config
├── src/
│   └── my_service/
│       ├── __init__.py
│       ├── __main__.py             # Entrypoint — HTTP server with graceful shutdown
│       ├── config.py               # Env-based config with .env support in dev mode
│       ├── logging_setup.py        # JSON in prod, colorized in dev
│       ├── version.py              # Build-time version info
│       └── api/
│           ├── routes.py           # Top-level route registration
│           ├── health.py           # GET /health
│           └── v1/
│               ├── routes.py       # Versioned route registration
│               └── version.py      # GET /api/v1/version
├── tests/
│   └── test_version.py
└── scripts/
    └── generate_version.py         # Writes src/<slug>/version.py from git state
```

## Development workflow

```sh
uv sync                    # install runtime + dev deps into .venv/
uv run my-service          # run the service
uv run ruff check .        # lint
uv run ruff format .       # format
uv run mypy                # type check (strict)
uv run pytest              # tests
```

## Configuration

All configuration is via environment variables. In dev mode (terminal detected or `DEV_MODE=true`), a `.env` file is loaded automatically. Real environment variables always take precedence over `.env`.

| Variable                | Default       | Description                                  |
| ----------------------- | ------------- | -------------------------------------------- |
| `HTTP_HOST`             | `0.0.0.0`     | Bind address                                 |
| `HTTP_PORT`             | `8080`        | Listen port                                  |
| `HTTP_READ_TIMEOUT`     | `5s`          | Request read timeout                         |
| `HTTP_SHUTDOWN_TIMEOUT` | `30s`         | Graceful shutdown deadline                   |
| `LOG_LEVEL`             | `info`        | Log level (`debug`, `info`, `warn`, `error`) |
| `DEV_MODE`              | auto-detected | Colorized console logging when `true`        |

Durations accept a suffixed form like `5s`, `500ms`, `1m`, `2h`. Python's `http.server` does not expose a separate write timeout, so only `HTTP_READ_TIMEOUT` is configurable (unlike the Go sibling template).

## Baking a version

`src/my_service/version.py` starts with `VERSION = "dev"`. Your build pipeline can overwrite it by running:

```sh
uv run python scripts/generate_version.py
```

This writes `<branch>-<shortsha>` (plus `-$BUILD_NUMBER` if that env var is set) and prints the version to stdout.

## Updating

To pull in template updates after initial generation:

```sh
copier update
```
