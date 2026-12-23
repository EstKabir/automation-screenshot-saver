import tempfile
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPageSize, QPainter, QPdfWriter

from ..infrastructure.screenshot_storage import screenshot_paths


EXPORT_FILENAME = "screenshot-saver-export.pdf"


def export_screenshots_to_pdf(directory: Path) -> Path:
    screenshots = screenshot_paths(directory)
    if not screenshots:
        raise ValueError("Não há capturas PNG para exportar nesta pasta.")

    destination = directory / EXPORT_FILENAME
    with tempfile.NamedTemporaryFile(
        dir=directory, prefix=".screenshot-saver-export-", suffix=".pdf", delete=False
    ) as temporary_file:
        temporary_path = Path(temporary_file.name)

    try:
        writer = QPdfWriter(str(temporary_path))
        writer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
        painter = QPainter()
        if not painter.begin(writer):
            raise OSError("Não foi possível iniciar a criação do PDF.")
        try:
            page_rect = writer.pageLayout().paintRectPixels(writer.resolution())
            for index, screenshot in enumerate(screenshots):
                if index and not writer.newPage():
                    raise OSError("Não foi possível adicionar uma página ao PDF.")
                image = QImage(str(screenshot))
                if image.isNull():
                    raise ValueError(f"Não foi possível ler a imagem: {screenshot.name}")
                scaled_size = image.size().scaled(
                    page_rect.size(), Qt.AspectRatioMode.KeepAspectRatio
                )
                image_rect = page_rect
                image_rect.setSize(scaled_size)
                image_rect.moveCenter(page_rect.center())
                painter.drawImage(image_rect, image)
        finally:
            painter.end()
        temporary_path.replace(destination)
    finally:
        temporary_path.unlink(missing_ok=True)

    return destination
