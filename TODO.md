# TODO

## Critical

- [ ] Fix Copier/Jinja template syntax collision in HTML files — `_templates_suffix: ""` causes Copier to consume `{% block %}` and `{% extends %}` tags meant for Litestar's Jinja runtime. Use `{% raw %}` blocks or change `_templates_suffix` to `.jinja`.
- [ ] Fix `if not value:` → `if value is None:` in `_env_str`, `_env_int`, `_env_bool`, `_env_duration` — current code treats empty string and `"0"` as unset, silently falling back to defaults.
- [ ] Add SRI integrity hashes to all CDN `<script>` and `<link>` tags in `base.html` (daisyui, tailwind, htmx). Pin to exact versions.

## High

- [ ] Wire `Config` into `create_app()` via Litestar dependency injection — handlers currently have no way to access configuration.
- [ ] Replace flat handler registration in `app.py` with Litestar `Router` composition. Fix API versioning to use `Router(path="/api/v1", ...)` with relative handler paths instead of hardcoded full paths.
- [ ] Sanitize branch name and `BUILD_NUMBER` in `generate_version.py` before writing into Python source — unsanitized input is a code injection vector.
- [ ] Rewrite `README.md` — it describes a stdlib `http.server` project with no frameworks, references nonexistent `HTTP_READ_TIMEOUT` / `HTTP_SHUTDOWN_TIMEOUT` env vars.
- [ ] Add `CLAUDE.md` with setup commands (`uv sync`), run/test/lint commands, architecture summary, conventions, and how to add new routes.
- [ ] Add CORS configuration (`CORSConfig`) to the Litestar app.
- [ ] Add CSRF protection (`CSRFConfig`) — the app serves HTML and uses HTMX.
- [ ] Verify `litestar.contrib.jinja` import path — may be deprecated in favor of `litestar.plugins.jinja` in recent Litestar 2.x releases.

## Medium

- [ ] Remove dead code: `_env_duration`, `_DURATION_RE`, `_DURATION_UNITS` in `config.py` (never called).
- [ ] Remove or repurpose empty `api/routes.py` and `api/v1/routes.py` — they suggest a pattern that doesn't exist and mislead developers.
- [ ] Add security response headers middleware (CSP, X-Content-Type-Options, X-Frame-Options, HSTS, Referrer-Policy).
- [ ] Custom `.env` parser does not strip surrounding quotes from values — `HTTP_HOST="127.0.0.1"` includes literal quote characters.
- [ ] Add sensitive key redaction to logging extras (`password`, `token`, `secret`, `authorization`, `api_key`).
- [ ] Default bind address `0.0.0.0` in dev mode — should default to `127.0.0.1` when `dev_mode` is True.
- [ ] `generate_version.py` returns literal `"HEAD"` on detached HEAD state (common in CI) — detect and fall back to tag or full SHA.
- [ ] Derive `_RESERVED_ATTRS` in `logging_setup.py` from a dummy `LogRecord` instead of hardcoding — brittle against future Python versions.
- [ ] Add `"logger": record.name` to JSON log output.
- [ ] Add `project_slug` validator in `copier.yml` to enforce valid Python identifier (`^[a-z][a-z0-9_]*$`).
- [ ] `project_slug` default doesn't handle spaces — `"My Project"` becomes `"my project"`. Replace spaces with underscores.
- [ ] Bump Python minimum from 3.11 to 3.12 (`.python-version`, `requires-python`, `target-version`, `python_version`).
- [ ] Jinja autoescape is implicit — explicitly configure `autoescape=True` for all template extensions.
- [ ] Add error handling middleware that returns structured JSON errors and logs exceptions.
- [ ] Add request-ID middleware for observability.

## Low

- [ ] Add `.env.example` with all supported environment variables.
- [ ] Add `Makefile` with targets: `run`, `test`, `lint`, `format`, `typecheck`, `check`.
- [ ] Add `tests/conftest.py` with shared `TestClient` fixture.
- [ ] Add `tests/test_config.py` with unit tests for config parsing helpers.
- [ ] Add `.pre-commit-config.yaml` with ruff and mypy hooks.
- [ ] Add GitHub Actions CI workflow (`.github/workflows/ci.yml`) running ruff, mypy, pytest.
- [ ] Add `Dockerfile` (multi-stage, using uv).
- [ ] Add `.editorconfig` for cross-tool consistency.
- [ ] HTMX health check button renders raw JSON — use a dedicated HTML fragment endpoint or client-side formatting.
- [ ] `_load_dotenv` path is relative to CWD, not project root — document or fix.
- [ ] `httpx` in dev dependencies appears unused directly — add comment that it is a transitive dependency of `litestar.testing`.
- [ ] Add `_answers_file` to `copier.yml`.
- [ ] Add Copier post-generation `_tasks` (e.g., `git init`, `uv sync`).
- [ ] Split health check into `/healthz` (liveness) and `/readyz` (readiness) for Kubernetes deployments.
- [ ] Add OpenTelemetry stub or copier option for distributed tracing.
- [ ] Consider adding `"ANN"` and `"S"` to ruff lint rule selection.
- [ ] `generate_version.py` uses `sys.exit(1)` inside `_git()` helper — replace with raised exception for testability.
- [ ] Add `tests/__init__.py` for mypy and IDE compatibility.
