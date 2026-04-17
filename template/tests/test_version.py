"""Smoke test — verify the package imports and ``VERSION`` is a non-empty string."""

from {{ project_slug }}.version import VERSION


def test_version_is_non_empty_string() -> None:
    assert isinstance(VERSION, str)
    assert VERSION
