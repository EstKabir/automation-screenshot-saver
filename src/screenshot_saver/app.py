import os
import sys
import tomllib
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from .controllers.capture_controller import CaptureController
from .infrastructure.settings_store import Settings
from .ui.views.main_window import MainWindow


_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_ICON_PATH = _PROJECT_ROOT / "src" / "assets" / "images" / "ico.png"
with (_PROJECT_ROOT / "pyproject.toml").open("rb") as _project_file:
    _PROJECT_VERSION = tomllib.load(_project_file)["project"]["version"]


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Screenshot Saver")
    app.setWindowIcon(QIcon(str(_ICON_PATH)))
    if (
        os.environ.get("XDG_SESSION_TYPE", "").lower() == "wayland"
        or app.platformName() != "xcb"
    ):
        QMessageBox.critical(
            None,
            "Ambiente não suportado",
            "Esta versão requer uma sessão Linux X11 com a plataforma Qt xcb.",
        )
        return 1
    if any(screen.devicePixelRatio() != 1 for screen in app.screens()):
        QMessageBox.critical(
            None,
            "Escala não suportada",
            "Esta versão requer escala de tela 100% em todos os monitores.",
        )
        return 1
    settings = Settings()
    window = MainWindow(
        _PROJECT_VERSION,
        _ICON_PATH,
        settings.last_directory(),
        settings.last_suffix(),
    )
    controller = CaptureController(window, settings)
    window.show()
    controller.restore_last_session()
    return app.exec()
