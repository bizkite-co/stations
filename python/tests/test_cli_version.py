from __future__ import annotations

import subprocess
from pathlib import Path

from stations import cli


def test_version_release_delegates_to_verkit_with_project_root(
    tmp_path: Path, monkeypatch
) -> None:
    project_root = tmp_path / "python"
    project_root.mkdir()
    (project_root / "pyproject.toml").write_text(
        '[project]\nname = "stations-pattern"\nversion = "1.2.3"\n',
        encoding="utf-8",
    )
    calls: list[tuple[list[str], Path]] = []

    def fake_run(command: list[str], *, cwd: Path, check: bool) -> subprocess.CompletedProcess:
        calls.append((command, cwd))
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(cli.subprocess, "run", fake_run)

    result = cli.main(["version", "release", "patch", "--no-push", "--project-root", str(project_root)])

    assert result == 0
    assert calls == [
        (
            [
                "verkit",
                "release",
                "patch",
                "--project-root",
                str(project_root),
                "--no-push",
            ],
            tmp_path,
        )
    ]


def test_find_stations_project_root_from_repository_root(tmp_path: Path) -> None:
    project_root = tmp_path / "python"
    project_root.mkdir()
    (project_root / "pyproject.toml").write_text(
        '[project]\nname = "stations-pattern"\nversion = "1.2.3"\n',
        encoding="utf-8",
    )

    assert cli._find_stations_project_root(tmp_path) == project_root
