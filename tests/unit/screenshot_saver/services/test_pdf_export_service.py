import pytest
from PySide6.QtGui import QColor, QImage
from PySide6.QtPdf import QPdfDocument

from src.screenshot_saver.services.pdf_export_service import (
    EXPORT_FILENAME,
    export_screenshots_to_pdf,
)


def save_png(path, color):
    image = QImage(40, 30, QImage.Format.Format_RGB32)
    image.fill(QColor(color))
    assert image.save(str(path), "PNG")


def test_export_creates_pdf_and_replaces_only_previous_export(application, tmp_path):
    first_capture = tmp_path / "000001.png"
    second_capture = tmp_path / "000002.png"
    save_png(first_capture, "red")
    save_png(second_capture, "blue")
    (tmp_path / "other.png").write_bytes(b"not a numbered screenshot")
    destination = tmp_path / EXPORT_FILENAME
    destination.write_bytes(b"old export")

    result = export_screenshots_to_pdf(tmp_path)

    assert result == destination
    assert destination.read_bytes().startswith(b"%PDF-")
    document = QPdfDocument()
    document.load(str(destination))
    assert document.pageCount() == 2
    assert first_capture.exists()
    assert second_capture.exists()
    assert (tmp_path / "other.png").exists()
    assert sorted(path.name for path in tmp_path.iterdir()) == [
        "000001.png",
        "000002.png",
        "other.png",
        EXPORT_FILENAME,
    ]


def test_export_without_captures_fails_without_changing_previous_pdf(tmp_path):
    destination = tmp_path / EXPORT_FILENAME
    destination.write_bytes(b"keep this")

    with pytest.raises(ValueError, match="Não há capturas"):
        export_screenshots_to_pdf(tmp_path)

    assert destination.read_bytes() == b"keep this"


def test_invalid_capture_fails_without_changing_previous_pdf(tmp_path):
    (tmp_path / "000001.png").write_bytes(b"not an image")
    destination = tmp_path / EXPORT_FILENAME
    destination.write_bytes(b"keep this")

    with pytest.raises(ValueError, match="Não foi possível ler"):
        export_screenshots_to_pdf(tmp_path)

    assert destination.read_bytes() == b"keep this"
    assert sorted(path.name for path in tmp_path.iterdir()) == [
        "000001.png",
        EXPORT_FILENAME,
    ]
