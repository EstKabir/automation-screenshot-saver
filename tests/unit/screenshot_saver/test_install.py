import configparser
import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _prepare_build(tmp_path):
    root = tmp_path / "projeto"
    (root / "scripts").mkdir(parents=True)
    (root / "dist").mkdir()
    (root / "src" / "assets" / "images").mkdir(parents=True)
    shutil.copy(PROJECT_ROOT / "scripts" / "install-local.sh", root / "scripts")
    (root / "dist" / "screenshot-saver").write_bytes(b"executavel")
    (root / "src" / "assets" / "images" / "ico.png").write_bytes(b"icone")
    return root


def test_install_creates_launcher_outside_project(tmp_path):
    root = _prepare_build(tmp_path)
    data_home = tmp_path / 'dados com espaço % " $ ` \\'
    env = {**os.environ, "HOME": str(tmp_path), "XDG_DATA_HOME": str(data_home)}

    subprocess.run(
        ["bash", str(root / "scripts" / "install-local.sh")],
        cwd=tmp_path,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )

    app_dir = data_home / "screenshot-saver"
    binary = app_dir / "screenshot-saver"
    assert binary.read_bytes() == b"executavel"
    assert os.access(binary, os.X_OK)
    assert (app_dir / "ico.png").read_bytes() == b"icone"
    desktop = configparser.ConfigParser(interpolation=None)
    desktop.read(data_home / "applications" / "screenshot-saver.desktop")
    entry = desktop["Desktop Entry"]
    assert entry["Exec"].startswith('/usr/bin/env "')
    assert '%%' in entry["Exec"]
    assert '\\\\"' in entry["Exec"]
    assert '\\\\$' in entry["Exec"]
    assert '\\\\`' in entry["Exec"]
    assert '\\\\\\\\' in entry["Exec"]
    assert entry["Icon"] == str(app_dir / "ico.png").replace("\\", "\\\\")
    assert entry["Terminal"] == "false"


def test_install_reports_missing_build(tmp_path):
    root = _prepare_build(tmp_path)
    (root / "dist" / "screenshot-saver").unlink()

    result = subprocess.run(
        ["bash", str(root / "scripts" / "install-local.sh")],
        env={**os.environ, "HOME": str(tmp_path), "XDG_DATA_HOME": str(tmp_path / "data")},
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "Gere o build" in result.stderr
    assert not (tmp_path / "data").exists()


def test_install_defaults_to_user_data_directory(tmp_path):
    root = _prepare_build(tmp_path)
    env = {**os.environ, "HOME": str(tmp_path)}
    env.pop("XDG_DATA_HOME", None)

    subprocess.run(
        ["bash", str(root / "scripts" / "install-local.sh")],
        cwd=tmp_path,
        env=env,
        check=True,
        capture_output=True,
    )

    assert (tmp_path / ".local/share/applications/screenshot-saver.desktop").is_file()
    assert (tmp_path / ".local/share/screenshot-saver/screenshot-saver").is_file()


def test_install_rejects_relative_xdg_data_home(tmp_path):
    root = _prepare_build(tmp_path)

    result = subprocess.run(
        ["bash", str(root / "scripts" / "install-local.sh")],
        cwd=tmp_path,
        env={**os.environ, "HOME": str(tmp_path), "XDG_DATA_HOME": "relativo"},
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "caminho absoluto" in result.stderr
    assert not (tmp_path / "relativo").exists()


@pytest.mark.skipif(shutil.which("gio") is None, reason="gio não está instalado")
def test_launcher_runs_binary_with_special_characters_in_path(tmp_path):
    root = _prepare_build(tmp_path)
    binary = root / "dist" / "screenshot-saver"
    binary.write_text('#!/bin/sh\nprintf ok > "$MARKER"\n')
    data_home = tmp_path / 'dados com espaço % " $ ` \\'
    marker = tmp_path / "executado"
    env = {
        **os.environ,
        "HOME": str(tmp_path),
        "XDG_DATA_HOME": str(data_home),
        "MARKER": str(marker),
    }
    subprocess.run(
        ["bash", str(root / "scripts" / "install-local.sh")],
        cwd=tmp_path,
        env=env,
        check=True,
        capture_output=True,
    )
    subprocess.run(
        ["gio", "launch", str(data_home / "applications" / "screenshot-saver.desktop")],
        cwd=tmp_path,
        env=env,
        check=True,
        capture_output=True,
    )
    deadline = time.monotonic() + 5
    while not marker.exists() and time.monotonic() < deadline:
        time.sleep(0.05)

    assert marker.read_text() == "ok"
