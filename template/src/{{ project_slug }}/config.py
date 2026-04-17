"""Environment-based configuration.

All values are loaded from environment variables with sensible defaults. In dev
mode (detected via stderr TTY or ``DEV_MODE=true``), a ``.env`` file is loaded
automatically; real environment variables always take precedence over values
in ``.env``.
"""

import os
import re
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class HTTPConfig:
    """HTTP server configuration."""

    host: str
    port: int


@dataclass(frozen=True)
class LogConfig:
    """Logging configuration."""

    level: str
    dev_mode: bool


@dataclass(frozen=True)
class Config:
    """Top-level application configuration."""

    http: HTTPConfig
    log: LogConfig
    csrf_secret: str


def load() -> Config:
    """Load configuration from the environment.

    Raises:
        ValueError: if any value is invalid (e.g. out-of-range port, unparseable
            duration, non-boolean ``DEV_MODE``).
    """
    dev_mode = _env_bool("DEV_MODE", _is_terminal())
    if dev_mode:
        _load_dotenv(".env")
        # Re-read DEV_MODE — .env may have set it explicitly.
        dev_mode = _env_bool("DEV_MODE", dev_mode)

    cfg = Config(
        http=HTTPConfig(
            host=_env_str("HTTP_HOST", "0.0.0.0"),
            port=_env_int("HTTP_PORT", 8080),
        ),
        log=LogConfig(
            level=_env_str("LOG_LEVEL", "info"),
            dev_mode=dev_mode,
        ),
        csrf_secret=_env_str("CSRF_SECRET", "change-me-before-deploying"),
    )
    _validate(cfg)
    return cfg


def _validate(cfg: Config) -> None:
    errs: list[str] = []
    if cfg.http.port < 1 or cfg.http.port > 65535:
        errs.append(f"HTTP_PORT {cfg.http.port} is out of range")
    if errs:
        joined = "\n  - ".join(errs)
        raise ValueError(f"configuration errors:\n  - {joined}")


def _env_str(key: str, fallback: str) -> str:
    value = os.environ.get(key)
    return value if value is not None else fallback


def _env_int(key: str, fallback: int) -> int:
    value = os.environ.get(key)
    if value is None:
        return fallback
    try:
        return int(value)
    except ValueError:
        raise ValueError(f"env {key!r} must be an integer, got {value!r}") from None


_TRUTHY = frozenset({"1", "t", "true", "yes", "y", "on"})
_FALSY = frozenset({"0", "f", "false", "no", "n", "off"})


def _env_bool(key: str, fallback: bool) -> bool:
    value = os.environ.get(key)
    if value is None:
        return fallback
    lowered = value.strip().lower()
    if lowered in _TRUTHY:
        return True
    if lowered in _FALSY:
        return False
    raise ValueError(f"env {key!r} must be a boolean, got {value!r}")


_DURATION_RE = re.compile(r"^\s*(\d+(?:\.\d+)?)(ns|us|ms|s|m|h)?\s*$")
_DURATION_UNITS: dict[str, float] = {
    "ns": 1e-9,
    "us": 1e-6,
    "ms": 1e-3,
    "s": 1.0,
    "m": 60.0,
    "h": 3600.0,
    "": 1.0,
}


def _env_duration(key: str, fallback: float) -> float:
    """Parse a duration string (e.g. ``"5s"``, ``"1m"``, ``"500ms"``) to seconds.

    A bare number is interpreted as seconds. Returns ``fallback`` if unset.
    """
    value = os.environ.get(key)
    if value is None:
        return fallback
    match = _DURATION_RE.match(value)
    if match is None:
        raise ValueError(f"env {key!r} must be a duration (e.g. 5s, 1m, 500ms), got {value!r}")
    num = float(match.group(1))
    unit = match.group(2) or ""
    return num * _DURATION_UNITS[unit]


def _load_dotenv(path: str) -> None:
    """Read a ``.env`` file and set any variables not already in the environment.

    Existing environment variables take precedence. Silently does nothing if
    the file does not exist.
    """
    try:
        with open(path, encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    continue
                key, _, value = line.partition("=")
                key = key.strip()
                value = value.strip()
                if key and key not in os.environ:
                    os.environ[key] = value
    except FileNotFoundError:
        return


def _is_terminal() -> bool:
    try:
        return sys.stderr.isatty()
    except (AttributeError, ValueError):
        return False
