import os
import sys
from pathlib import Path

from mss.exception import ScreenShotError
from PySide6.QtCore import QRect, QTimer, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from .area import Area
from .capture import capture_to_directory
from .overlay import SelectionOverlay
from .settings import Settings
from .storage import validate_directory


class MainWindow(QMainWindow):
    def __init__(self, settings: Settings) -> None:
        super().__init__()
        self.settings = settings
        self.directory: Path | None = None
        self.overlay: SelectionOverlay | None = None
        self.setWindowTitle("Screenshot Saver")
        self.setMinimumWidth(440)

        self.pages = QStackedWidget()
        self.setCentralWidget(self.pages)
        self._create_configuration_page()
        self._create_capture_page()

    def _create_configuration_page(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("Selecione a pasta onde as capturas serão salvas:"))
        row = QHBoxLayout()
        self.directory_input = QLineEdit(self.settings.last_directory())
        self.directory_input.setPlaceholderText("Pasta de destino")
        browse = QPushButton("Procurar...")
        browse.clicked.connect(self._browse)
        row.addWidget(self.directory_input)
        row.addWidget(browse)
        layout.addLayout(row)
        start = QPushButton("Continuar")
        start.clicked.connect(self._start_capture)
        layout.addWidget(start)
        self.pages.addWidget(page)

    def _create_capture_page(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        label = QLabel(
            "Arraste o retângulo azul para movê-lo. Arraste o canto inferior "
            "direito para redimensionar."
        )
        label.setWordWrap(True)
        layout.addWidget(label)
        self.destination_label = QLabel()
        self.destination_label.setWordWrap(True)
        self.destination_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.destination_label)
        capture = QPushButton("Tirar foto")
        capture.clicked.connect(self._take_screenshot)
        layout.addWidget(capture)
        back = QPushButton("Alterar pasta")
        back.clicked.connect(self._configure)
        layout.addWidget(back)
        self.pages.addWidget(page)

    def _browse(self) -> None:
        directory = QFileDialog.getExistingDirectory(
            self, "Selecionar pasta", self.directory_input.text()
        )
        if directory:
            self.directory_input.setText(directory)

    def _start_capture(self) -> None:
        text = self.directory_input.text().strip()
        if not text:
            QMessageBox.warning(self, "Pasta inválida", "Selecione uma pasta existente.")
            return
        directory = Path(text).expanduser().resolve()
        try:
            validate_directory(directory)
            self.settings.set_directory(directory)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Pasta inválida", str(error))
            return

        self.directory = directory
        self.directory_input.setText(str(directory))
        self.destination_label.setText(f"Pasta: {directory}")
        if self.overlay is None:
            screen = self.screen()
            available = screen.availableGeometry()
            width = min(400, available.width())
            height = min(300, available.height())
            geometry = QRect(0, 0, width, height)
            geometry.moveCenter(available.center())
            self.overlay = SelectionOverlay(geometry)
        self.pages.setCurrentIndex(1)
        self.overlay.show()

    def _configure(self) -> None:
        if self.overlay is not None:
            self.overlay.hide()
        self.pages.setCurrentIndex(0)

    def _take_screenshot(self) -> None:
        if self.overlay is None or self.directory is None:
            return
        geometry = self.overlay.geometry()
        area = Area(geometry.x(), geometry.y(), geometry.width(), geometry.height())
        self.overlay.hide()
        self.hide()
        QGuiApplication.sync()
        QTimer.singleShot(300, lambda: self._finish_capture(area))

    def _finish_capture(self, area: Area) -> None:
        error_message = None
        try:
            if self.directory is None:
                raise ValueError("Selecione uma pasta antes de capturar.")
            destination = capture_to_directory(area, self.directory)
        except (OSError, ValueError, ScreenShotError) as error:
            error_message = str(error)
        finally:
            self.show()
            if self.overlay is not None:
                self.overlay.show()
        if error_message is not None:
            QMessageBox.critical(self, "Erro ao capturar", error_message)
        else:
            self.statusBar().showMessage(f"Imagem salva: {destination}", 8000)

    def closeEvent(self, event) -> None:
        if self.overlay is not None:
            self.overlay.close()
        super().closeEvent(event)


def main() -> int:
    app = QApplication(sys.argv)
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
    window = MainWindow(Settings())
    window.show()
    return app.exec()
