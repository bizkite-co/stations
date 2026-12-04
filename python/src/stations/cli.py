"""Stations CLI for read-only inspection and verkit-backed releases."""

from __future__ import annotations

import argparse
import logging
import re
import subprocess
import sys
from pathlib import Path


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stations",
        description="Stations substrate tools (inspect is read-only).",
    )
    parser.add_argument(
        "--version",
        action="store_true",
        help="Print package version and exit",
    )
    sub = parser.add_subparsers(dest="command")

    inspect_p = sub.add_parser(
        "inspect",
        help="Read-only render of a conforming station root",
    )
    inspect_p.add_argument(
        "root",
        nargs="?",
        default=".",
        help="Station root or parent directory (local path). Default: cwd",
    )
    inspect_p.add_argument(
        "--plain",
        action="store_true",
        help="Plain text output (no Rich)",
    )
    inspect_p.add_argument(
        "--no-leases",
        action="store_true",
        help="Skip lease JSON content parsing (structure counts only)",
    )
    inspect_p.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Debug logging",
    )

    version_p = sub.add_parser(
        "version",
        help="Version and release operations through verkit",
    )
    version_sub = version_p.add_subparsers(dest="version_command")
    inspect_version_p = version_sub.add_parser(
        "inspect",
        help="Show the Stations project version through verkit",
    )
    inspect_version_p.add_argument(
        "--project-root",
        type=Path,
        help="Stations Python project directory (default: detect this checkout)",
    )
    release_p = version_sub.add_parser(
        "release",
        help="Promote the package version, tag it, and push through verkit",
    )
    release_p.add_argument("part", choices=["major", "minor", "patch"])
    release_p.add_argument(
        "--project-root",
        type=Path,
        help="Stations Python project directory (default: detect this checkout)",
    )
    release_p.add_argument(
        "--no-push",
        action="store_true",
        help="Create the version commit and tag locally without pushing",
    )
    return parser


def _is_stations_project(project_root: Path) -> bool:
    pyproject = project_root / "pyproject.toml"
    if not pyproject.is_file():
        return False
    try:
        content = pyproject.read_text(encoding="utf-8")
    except OSError:
        return False
    project_section = re.search(r"(?ms)^\[project\]\s*(.*?)(?=^\[|\Z)", content)
    return bool(
        project_section
        and re.search(
            r"(?m)^name\s*=\s*['\"]stations-pattern['\"]\s*$",
            project_section.group(1),
        )
    )


def _find_stations_project_root(start: Path | None = None) -> Path:
    """Find this repository's Python project from cwd or the source checkout."""
    start = (start or Path.cwd()).resolve()
    for directory in (start, *start.parents):
        if _is_stations_project(directory):
            return directory
        nested_project = directory / "python"
        if _is_stations_project(nested_project):
            return nested_project

    # In an editable install, the CLI source remains inside this checkout.
    source_project = Path(__file__).resolve().parents[2]
    if _is_stations_project(source_project):
        return source_project

    raise RuntimeError(
        "Could not find the stations-pattern Python project. Run this command "
        "from its checkout or pass --project-root."
    )


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.version:
        from stations import __version__

        print(__version__)
        return 0

    if args.command is None:
        parser.print_help()
        return 0

    if args.command == "inspect":
        logging.basicConfig(
            level=logging.DEBUG if args.verbose else logging.WARNING,
            format="%(levelname)s %(name)s: %(message)s",
        )
        root = str(Path(args.root).expanduser().resolve())
        if not Path(root).exists():
            logging.error("path does not exist: %s", root)
            return 2
        from stations.inspect import inspect_and_render

        inspect_and_render(
            root,
            parse_leases=not args.no_leases,
            plain=args.plain,
        )
        return 0

    if args.command == "version":
        try:
            version_command = args.version_command or "inspect"
            project_root = (
                args.project_root.resolve()
                if getattr(args, "project_root", None)
                else _find_stations_project_root()
            )
            if not _is_stations_project(project_root):
                logging.error(
                    "project root must contain the stations-pattern pyproject.toml: %s",
                    project_root,
                )
                return 2
            if version_command == "inspect":
                command = [
                    "verkit",
                    "inspect",
                    "--project-root",
                    str(project_root),
                ]
            else:
                command = [
                    "verkit",
                    "release",
                    args.part,
                    "--project-root",
                    str(project_root),
                ]
                if args.no_push:
                    command.append("--no-push")
            return subprocess.run(command, cwd=project_root.parent, check=False).returncode
        except FileNotFoundError:
            logging.error("verkit was not found on PATH; install or activate verkit first")
            return 127
        except RuntimeError as exc:
            logging.error("%s", exc)
            return 2

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
