from pathlib import Path

from PySide6.QtCore import QRect, QSettings


class Settings:
    def __init__(self) -> None:
        self._settings = QSettings("ScreenshotSaver", "ScreenshotSaver")

    def last_directory(self) -> str:
        return self._settings.value("directory", "", type=str)

    def set_directory(self, directory: Path) -> None:
        self._settings.setValue("directory", str(directory))
        self._sync()

    def last_suffix(self) -> str:
        return self._settings.value("suffix", "", type=str)

    def set_last_suffix(self, suffix: str) -> None:
        self._settings.setValue("suffix", suffix)
        self._sync()

    def last_selection_geometry(self) -> QRect | None:
        geometry = self._settings.value("selection_geometry")
        if not isinstance(geometry, QRect) or geometry.width() <= 0 or geometry.height() <= 0:
            return None
        return QRect(geometry)

    def set_selection_geometry(self, geometry: QRect) -> None:
        if geometry.width() <= 0 or geometry.height() <= 0:
            raise ValueError("A área de seleção deve ter largura e altura positivas.")
        self._settings.setValue("selection_geometry", geometry)
        self._sync()

    def _sync(self) -> None:
        self._settings.sync()
        if self._settings.status() != QSettings.Status.NoError:
            raise OSError("Não foi possível salvar as configurações.")
