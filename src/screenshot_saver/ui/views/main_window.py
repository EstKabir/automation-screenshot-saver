from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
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
    browse_requested = Signal()
    start_capture_requested = Signal()
    capture_requested = Signal()
    configure_requested = Signal()
    close_requested = Signal()

    CONFIGURATION_PAGE = 0
    CAPTURE_PAGE = 1

    def __init__(
        self,
        project_version: str,
        icon_path: Path,
        initial_directory: str,
        initial_suffix: str = "",
    ) -> None:
        super().__init__()
        self.setWindowTitle(f"Screenshot Saver v{project_version}")
        self.setWindowIcon(QIcon(str(icon_path)))
        self.setStyleSheet(_WINDOW_STYLE)
        self.setMinimumWidth(440)
        self.resize(520, 380)

        self.pages = QStackedWidget()
        self.setCentralWidget(self.pages)
        self._create_configuration_page(initial_directory)
        self._create_capture_page(initial_suffix)

    def _create_configuration_page(self, initial_directory: str) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 26, 28, 26)
        layout.setSpacing(16)
        title = QLabel("Configurar capturas")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        layout.addWidget(QLabel("Selecione a pasta onde as capturas serão salvas:"))
        row = QHBoxLayout()
        self.directory_input = QLineEdit(initial_directory)
        self.directory_input.setPlaceholderText("Pasta de destino")
        browse = QPushButton("Procurar...")
        browse.clicked.connect(self.browse_requested.emit)
        row.addWidget(self.directory_input)
        row.addWidget(browse)
        layout.addLayout(row)
        start = QPushButton("Continuar")
        start.clicked.connect(self.start_capture_requested.emit)
        layout.addWidget(start)
        self.pages.addWidget(page)

    def _create_capture_page(self, initial_suffix: str) -> None:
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
        self.destination_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        layout.addWidget(self.destination_label)
        layout.addWidget(QLabel("Sufixo do nome do arquivo (opcional):"))
        self.suffix_input = QLineEdit(initial_suffix)
        self.suffix_input.setPlaceholderText("Ex.: teste do arquivo")
        layout.addWidget(self.suffix_input)
        capture = QPushButton("Tirar foto")
        capture.clicked.connect(self.capture_requested.emit)
        layout.addWidget(capture)
        back = QPushButton("Configurações")
        back.clicked.connect(self.configure_requested.emit)
        layout.addWidget(back)
        self.pages.addWidget(page)

    def choose_directory(self) -> str:
        return QFileDialog.getExistingDirectory(
            self, "Selecionar pasta", self.directory_input.text()
        )

    def set_destination(self, directory: Path) -> None:
        self.destination_label.setText(f"Pasta: {directory}")

    def show_warning(self, title: str, message: str) -> None:
        QMessageBox.warning(self, title, message)

    def show_error(self, title: str, message: str) -> None:
        QMessageBox.critical(self, title, message)

    def show_capture_status(self, destination: Path) -> None:
        self.statusBar().showMessage(f"Imagem salva: {destination}", 8000)

    def closeEvent(self, event) -> None:
        self.close_requested.emit()
        super().closeEvent(event)
