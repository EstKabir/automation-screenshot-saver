import os
import sys
import tomllib
from pathlib import Path

from mss.exception import ScreenShotError
from PySide6.QtCore import QRect, QTimer, Qt
from PySide6.QtGui import QGuiApplication, QIcon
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
from .storage import validate_directory, validate_suffix


def _geometry_fits_any_screen(geometry: QRect) -> bool:
    return any(
        screen.availableGeometry().contains(geometry)
        for screen in QGuiApplication.screens()
    )


_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_ICON_PATH = _PROJECT_ROOT / "src" / "assets" / "images" / "ico.png"
with (_PROJECT_ROOT / "pyproject.toml").open("rb") as _project_file:
    _PROJECT_VERSION = tomllib.load(_project_file)["project"]["version"]

_WINDOW_STYLE = """
QMainWindow, QStackedWidget, QStackedWidget > QWidget {
    background-color: #F2F6FC;
}
QLabel {
    color: #18324F;
    font-size: 14px;
}
QLabel#pageTitle {
    color: #123A66;
    font-size: 21px;
    font-weight: 700;
    padding-bottom: 8px;
    border-bottom: 3px solid #F4C542;
}
QLineEdit {
    background-color: #FFFFFF;
    color: #18324F;
    border: 1px solid #B8C9DC;
    border-radius: 7px;
    padding: 9px 11px;
    selection-background-color: #F4C542;
}
QLineEdit:focus {
    border: 2px solid #1769AA;
}
QPushButton {
    background-color: #1769AA;
    color: #FFFFFF;
    border: none;
    border-radius: 7px;
    padding: 10px 16px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #0D4F8B;
}
QPushButton:pressed {
    background-color: #F4C542;
    color: #18324F;
}
QStatusBar {
    background-color: #E5EEF8;
    color: #18324F;
}
"""


class MainWindow(QMainWindow):
    def __init__(self, settings: Settings) -> None:
        super().__init__()
        self.settings = settings
        self.directory: Path | None = None
        self.overlay: SelectionOverlay | None = None
        self.setWindowTitle(f"Screenshot Saver v{_PROJECT_VERSION}")
        self.setWindowIcon(QIcon(str(_ICON_PATH)))
        self.setStyleSheet(_WINDOW_STYLE)
        self.setMinimumWidth(440)
        self.resize(520, 380)

        self.pages = QStackedWidget()
        self.setCentralWidget(self.pages)
        self._create_configuration_page()
        self._create_capture_page()

    def _create_configuration_page(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 26, 28, 26)
        layout.setSpacing(16)
        title = QLabel("Configurar capturas")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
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
        layout.setContentsMargins(28, 26, 28, 26)
        layout.setSpacing(16)
        title = QLabel("Área de captura")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        label = QLabel(
            "Arraste as bordas do retângulo azul para movê-lo ou o canto inferior "
            "direito para redimensionar. O interior permite interagir com a janela atrás."
        )
        label.setWordWrap(True)
        layout.addWidget(label)
        self.destination_label = QLabel()
        self.destination_label.setWordWrap(True)
        self.destination_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.destination_label)
        layout.addWidget(QLabel("Sufixo do nome do arquivo (opcional):"))
        self.suffix_input = QLineEdit()
        self.suffix_input.setPlaceholderText("Ex.: teste do arquivo")
        layout.addWidget(self.suffix_input)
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
            geometry = self.settings.last_selection_geometry()
            if geometry is None or not _geometry_fits_any_screen(geometry):
                width = min(400, available.width())
                height = min(300, available.height())
                geometry = QRect(0, 0, width, height)
                geometry.moveCenter(available.center())
            self.overlay = SelectionOverlay(geometry)
            self.overlay.geometryChanged.connect(self._save_selection_geometry)
        self.pages.setCurrentIndex(1)
        self.overlay.show()

    def _save_selection_geometry(self, geometry: QRect) -> None:
        try:
            self.settings.set_selection_geometry(geometry)
        except OSError as error:
            if self.overlay is not None:
                self.overlay.hide()
            QMessageBox.warning(
                self,
                "Configuração não salva",
                f"Não foi possível salvar a posição e o tamanho da área: {error}",
            )
            if self.overlay is not None:
                self.overlay.show()

    def _configure(self) -> None:
        if self.overlay is not None:
            self.overlay.hide()
        self.pages.setCurrentIndex(0)

    def _take_screenshot(self) -> None:
        if self.overlay is None or self.directory is None:
            return
        suffix = self.suffix_input.text()
        try:
            validate_suffix(suffix)
        except ValueError as error:
            QMessageBox.warning(self, "Sufixo inválido", str(error))
            return
        geometry = self.overlay.geometry()
        area = Area(geometry.x(), geometry.y(), geometry.width(), geometry.height())
        self.overlay.hide()
        self.hide()
        QGuiApplication.sync()
        QTimer.singleShot(300, lambda: self._finish_capture(area, suffix))

    def _finish_capture(self, area: Area, suffix: str) -> None:
        error_message = None
        try:
            if self.directory is None:
                raise ValueError("Selecione uma pasta antes de capturar.")
            destination = capture_to_directory(area, self.directory, suffix)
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
    window = MainWindow(Settings())
    window.show()
    return app.exec()
