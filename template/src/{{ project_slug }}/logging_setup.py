"""Logging setup — JSON in production, colorized in dev mode.

Attach structured context with the standard ``extra=`` kwarg::

    import logging
    log = logging.getLogger(__name__)
    log.info("hello", extra={"user": "alice", "count": 3})

In dev mode, ``extra`` keys are rendered as an aligned ``key: value`` block
below the message. In prod mode, they're merged into a JSON line alongside
``time``, ``level``, and ``msg``. Avoid ``extra`` keys that collide with
reserved ``LogRecord`` attribute names (``name``, ``msg``, ``args``, etc.).
"""

import datetime as _dt
import json
import logging
import sys
from typing import Any

# --- ANSI escape codes ---------------------------------------------------

_ANSI_RESET = "\033[0m"
_ANSI_DIM = "\033[2m"

_DEBUG_BADGE = "\033[100m\033[97m"
_INFO_BADGE = "\033[44m\033[97m"
_WARN_BADGE = "\033[43m\033[30m"
_ERROR_BADGE = "\033[41m\033[97m"

_DEBUG_MSG = "\033[90m"
_INFO_MSG = "\033[97m"
_WARN_MSG = "\033[33m"
_ERROR_MSG = "\033[31m"

_ATTR_KEY = "\033[36m"

# Standard ``LogRecord`` attribute names — anything else in ``record.__dict__``
# is treated as a user-supplied ``extra``.
_RESERVED_ATTRS = frozenset(
    {
        "args",
        "asctime",
        "created",
        "exc_info",
        "exc_text",
        "filename",
        "funcName",
        "levelname",
        "levelno",
        "lineno",
        "message",
        "module",
        "msecs",
        "msg",
        "name",
        "pathname",
        "process",
        "processName",
        "relativeCreated",
        "stack_info",
        "thread",
        "threadName",
        "taskName",
    }
)


def setup(level: str = "info", dev_mode: bool = False) -> logging.Logger:
    """Configure the root logger.

    Args:
        level: One of ``debug``, ``info``, ``warn``/``warning``, ``error``.
            Unrecognized values fall back to ``info``.
        dev_mode: If ``True``, emit colorized human-readable output. Otherwise
            emit one JSON object per line.

    Returns:
        The configured root logger.
    """
    root = logging.getLogger()
    # Clear any existing handlers so repeated calls don't stack up.
    for existing in list(root.handlers):
        root.removeHandler(existing)

    root.setLevel(_parse_level(level))

    handler: logging.Handler = logging.StreamHandler(sys.stderr)
    formatter: logging.Formatter = _DevFormatter() if dev_mode else _JsonFormatter()
    handler.setFormatter(formatter)
    root.addHandler(handler)
    return root


def _parse_level(value: str) -> int:
    match value.strip().lower():
        case "debug":
            return logging.DEBUG
        case "warn" | "warning":
            return logging.WARNING
        case "error":
            return logging.ERROR
        case _:
            return logging.INFO


def _get_extras(record: logging.LogRecord) -> dict[str, Any]:
    return {
        k: v
        for k, v in record.__dict__.items()
        if k not in _RESERVED_ATTRS and not k.startswith("_")
    }


def _jsonable(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    return str(value)


class _JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "time": _dt.datetime.fromtimestamp(record.created, tz=_dt.UTC).isoformat(),
            "level": record.levelname.lower(),
            "msg": record.getMessage(),
        }
        for key, value in _get_extras(record).items():
            payload[key] = _jsonable(value)

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, separators=(",", ":"), default=str)


class _DevFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        badge, msg_color = _level_colors(record.levelno)
        timestamp = _dt.datetime.fromtimestamp(record.created).strftime("%I:%M:%S %p")
        # slog-style "WARN" abbreviation so the badge width stays 5.
        level_display = "WARN" if record.levelname == "WARNING" else record.levelname

        header = (
            f"{_ANSI_DIM}[ {timestamp} ]{_ANSI_RESET}  "
            f"{badge} {level_display:<5} {_ANSI_RESET}  "
            f"{msg_color}{record.getMessage()}{_ANSI_RESET}"
        )
        lines = [header]

        extras = _get_extras(record)
        if extras:
            max_key_len = max(len(k) for k in extras)
            for key, value in extras.items():
                padding = " " * (max_key_len - len(key))
                lines.append(f"  {_ATTR_KEY}{key}{padding}{_ANSI_RESET}: {value}")

        if record.exc_info:
            lines.append(self.formatException(record.exc_info))

        return "\n".join(lines)


def _level_colors(levelno: int) -> tuple[str, str]:
    if levelno >= logging.ERROR:
        return _ERROR_BADGE, _ERROR_MSG
    if levelno >= logging.WARNING:
        return _WARN_BADGE, _WARN_MSG
    if levelno >= logging.INFO:
        return _INFO_BADGE, _INFO_MSG
    return _DEBUG_BADGE, _DEBUG_MSG
