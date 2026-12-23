from pathlib import Path

from PySide6.QtCore import QSettings


class Settings:
    def __init__(self) -> None:
        self._settings = QSettings("ScreenshotSaver", "ScreenshotSaver")

    def last_directory(self) -> str:
        return self._settings.value("directory", "", type=str)

    def set_directory(self, directory: Path) -> None:
        self._settings.setValue("directory", str(directory))
        self._settings.sync()
        if self._settings.status() != QSettings.Status.NoError:
            raise OSError("Não foi possível salvar a configuração da pasta.")
