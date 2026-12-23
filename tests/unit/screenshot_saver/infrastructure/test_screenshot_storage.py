from pathlib import Path

import pytest

from src.screenshot_saver.infrastructure import screenshot_storage as storage


def test_next_number_uses_largest_matching_png(tmp_path):
    for name in (
        "000001.png",
        "000042_teste do arquivo.png",
        "999999.png",
        "1000000_outro.png",
        "123.png",
        "9000001_.png",
        "9000002_outro.txt",
        "9999999.jpg",
    ):
        (tmp_path / name).write_bytes(b"existing")
    (tmp_path / "9000000.png").mkdir()

    assert storage.next_number(tmp_path) == 1000001
    result = storage.save_png(tmp_path, b"image")
    assert result.name == "1000001.png"
    assert result.read_bytes() == b"image"


def test_screenshot_paths_include_only_saver_pngs_in_numeric_order(tmp_path):
    for name in (
        "000010.png",
        "000002_test.png",
        "000002.png",
        "000001.jpg",
        "capture.png",
        "000003.png",
    ):
        (tmp_path / name).write_bytes(b"image")

    assert [path.name for path in storage.screenshot_paths(tmp_path)] == [
        "000002.png",
        "000002_test.png",
        "000003.png",
        "000010.png",
    ]


def test_suffix_preserves_text_and_shares_sequence_with_plain_names(tmp_path):
    (tmp_path / "000003.png").write_bytes(b"existing")

    first = storage.save_png(tmp_path, b"one", " teste do arquivo ")
    second = storage.save_png(tmp_path, b"two")

    assert first.name == "000004_ teste do arquivo .png"
    assert first.read_bytes() == b"one"
    assert second.name == "000005.png"


@pytest.mark.parametrize("suffix", ["pasta/arquivo", "inválido\x00arquivo"])
def test_invalid_suffix_is_rejected_without_writing(tmp_path, suffix):
    with pytest.raises(ValueError, match="sufixo"):
        storage.save_png(tmp_path, b"image", suffix)
    assert list(tmp_path.iterdir()) == []


def test_first_name_and_collision_never_overwrite(tmp_path, monkeypatch):
    original_open = Path.open
    calls = 0

    def race(path, *args, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 1:
            with original_open(path, "wb") as existing:
                existing.write(b"other")
        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", race)
    result = storage.save_png(tmp_path, b"new")

    assert (tmp_path / "000001.png").read_bytes() == b"other"
    assert result.name == "000002.png"
    assert result.read_bytes() == b"new"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["000001.png", "000002.png"]


def test_suffixed_name_collision_never_overwrites(tmp_path, monkeypatch):
    original_open = Path.open
    calls = 0

    def race(path, *args, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 1:
            with original_open(path, "wb") as existing:
                existing.write(b"other")
        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", race)
    result = storage.save_png(tmp_path, b"new", "teste")

    assert (tmp_path / "000001_teste.png").read_bytes() == b"other"
    assert result.name == "000002_teste.png"
    assert result.read_bytes() == b"new"


def test_invalid_directory_and_failed_write_are_reported(tmp_path, monkeypatch):
    with pytest.raises(ValueError):
        storage.next_number(tmp_path / "missing")

    class FailedFile:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def write(self, data):
            raise OSError("disco cheio")

    original_open = Path.open

    def fail_write(path, *args, **kwargs):
        original_open(path, *args, **kwargs).close()
        return FailedFile()

    monkeypatch.setattr(Path, "open", fail_write)
    with pytest.raises(OSError, match="disco cheio"):
        storage.save_png(tmp_path, b"image")
    assert list(tmp_path.iterdir()) == []
