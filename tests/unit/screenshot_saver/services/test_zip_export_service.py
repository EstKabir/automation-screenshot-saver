import zipfile

import pytest

from src.screenshot_saver.services import zip_export_service
from src.screenshot_saver.services.zip_export_service import (
    EXPORT_FILENAME,
    export_directory_to_zip,
)


def test_export_includes_all_files_and_nested_directories_and_replaces_archive(
    tmp_path,
):
    (tmp_path / "capture.png").write_bytes(b"image")
    (tmp_path / "notes.txt").write_text("notes")
    nested = tmp_path / "nested" / "deeper"
    nested.mkdir(parents=True)
    (nested / "data.bin").write_bytes(b"data")
    (tmp_path / "empty").mkdir()
    destination = tmp_path / EXPORT_FILENAME
    destination.write_bytes(b"old archive")

    result = export_directory_to_zip(tmp_path)

    assert result == destination
    with zipfile.ZipFile(destination) as archive:
        assert set(archive.namelist()) == {
            "capture.png",
            "notes.txt",
            "nested/",
            "nested/deeper/",
            "nested/deeper/data.bin",
            "empty/",
        }
        assert archive.read("capture.png") == b"image"
        assert archive.read("nested/deeper/data.bin") == b"data"
        assert EXPORT_FILENAME not in archive.namelist()


def test_export_failure_preserves_previous_archive_and_removes_temporary_file(
    tmp_path, monkeypatch
):
    (tmp_path / "file.txt").write_text("content")
    destination = tmp_path / EXPORT_FILENAME
    destination.write_bytes(b"keep this")

    def fail_write(*args, **kwargs):
        raise OSError("write failed")

    monkeypatch.setattr(zip_export_service.zipfile.ZipFile, "write", fail_write)

    with pytest.raises(OSError, match="write failed"):
        export_directory_to_zip(tmp_path)

    assert destination.read_bytes() == b"keep this"
    assert sorted(path.name for path in tmp_path.iterdir()) == [
        "file.txt",
        EXPORT_FILENAME,
    ]
