"""Entrypoint for {{ project_name }}."""

import logging
import sys

import uvicorn

from {{ project_slug }} import config, logging_setup
from {{ project_slug }}.version import VERSION


def main() -> None:
    try:
        cfg = config.load()
    except ValueError as exc:
        print(f"invalid configuration: {exc}", file=sys.stderr)
        sys.exit(1)

    logging_setup.setup(level=cfg.log.level, dev_mode=cfg.log.dev_mode)
    log = logging.getLogger("{{ project_slug }}")

    log.info("starting {{ project_name }}", extra={"service_version": VERSION})

    uvicorn.run(
        "{{ project_slug }}.app:create_app",
        factory=True,
        host=cfg.http.host,
        port=cfg.http.port,
        log_level=cfg.log.level.lower(),
    )


if __name__ == "__main__":
    main()
