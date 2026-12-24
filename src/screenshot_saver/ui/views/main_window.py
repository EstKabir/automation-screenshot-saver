from pathlib import Path

from PySide6.QtCore import QPoint, QSize, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QToolButton,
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
QComboBox {
    background-color: #FFFFFF;
    color: #18324F;
    border: 1px solid #B8C9DC;
    border-radius: 7px;
    padding: 9px 11px;
}
QStatusBar {
    background-color: #E5EEF8;
    color: #18324F;
}
"""


def _create_camera_icon(color: QColor) -> QIcon:
    pixmap = QPixmap(24, 24)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(
        QPen(
            color,
            2,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )
    )
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRoundedRect(3, 7, 18, 13, 2, 2)
    painter.drawRoundedRect(8, 5, 6, 3, 1, 1)
    painter.drawEllipse(9, 10, 6, 6)
    painter.end()
    return QIcon(pixmap)


def _create_settings_icon(color: QColor) -> QIcon:
    pixmap = QPixmap(24, 24)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(
        QPen(
            color,
            2,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )
    )
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.translate(12, 12)
    for _ in range(8):
        painter.drawRoundedRect(-2, -11, 4, 5, 1, 1)
        painter.rotate(45)
    painter.drawEllipse(-7, -7, 14, 14)
    painter.drawEllipse(-2, -2, 4, 4)
    painter.end()
    return QIcon(pixmap)


def _create_export_icon(color: QColor) -> QIcon:
    pixmap = QPixmap(24, 24)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(
        QPen(
            color,
            2,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )
    )
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRoundedRect(5, 3, 14, 18, 2, 2)
    painter.drawLine(8, 7, 15, 7)
    painter.drawLine(12, 10, 12, 17)
    painter.drawLine(9, 14, 12, 17)
    painter.drawLine(15, 14, 12, 17)
    painter.end()
    return QIcon(pixmap)


def _create_menu_icon(color: QColor) -> QIcon:
    pixmap = QPixmap(24, 24)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(
        QPen(
            color,
            2,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
        )
    )
    for y in (6, 12, 18):
        painter.drawLine(4, y, 20, y)
    painter.end()
    return QIcon(pixmap)


def _create_eye_icon(visible: bool, color: QColor) -> QIcon:
    pixmap = QPixmap(24, 24)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(
        QPen(
            color,
            2,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )
    )
    painter.setBrush(Qt.BrushStyle.NoBrush)
    eye = QPainterPath()
    if visible:
        eye.moveTo(2, 12)
        eye.cubicTo(7, 4, 17, 4, 22, 12)
        eye.cubicTo(17, 20, 7, 20, 2, 12)
        painter.drawPath(eye)
        painter.drawEllipse(9, 9, 6, 6)
    else:
        eye.moveTo(3, 12)
        eye.cubicTo(7, 18, 17, 18, 21, 12)
        painter.drawPath(eye)
        painter.drawLine(7, 15, 5, 18)
        painter.drawLine(12, 16, 12, 19)
        painter.drawLine(17, 15, 19, 18)
    painter.end()
    return QIcon(pixmap)


class MainWindow(QMainWindow):
    browse_requested = Signal()
    start_capture_requested = Signal()
    capture_requested = Signal()
    area_visibility_requested = Signal()
    configure_requested = Signal()
    export_requested = Signal()
    export_action_requested = Signal()
    return_to_capture_requested = Signal()
    close_requested = Signal()

    CONFIGURATION_PAGE = 0
    CAPTURE_PAGE = 1
    EXPORT_PAGE = 2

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
        self._create_export_page()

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
        header = QHBoxLayout()
        header.addWidget(title, 1)
        self.menu_button = QToolButton()
        self.menu_button.setObjectName("menuButton")
        self.menu_button.setIcon(_create_menu_icon(QColor("#1769AA")))
        self.menu_button.setIconSize(QSize(22, 22))
        self.menu_button.setToolTip("Menu")
        self.menu_button.setAccessibleName("Menu")
        self.menu_button.setAutoRaise(True)
        self.capture_menu = QMenu(self.menu_button)
        configure_action = self.capture_menu.addAction(
            _create_settings_icon(QColor("#1769AA")), "Configuração"
        )
        configure_action.triggered.connect(self.configure_requested.emit)
        export_action = self.capture_menu.addAction(
            _create_export_icon(QColor("#1769AA")), "Exportar"
        )
        export_action.triggered.connect(self.export_requested.emit)
        self.menu_button.clicked.connect(self._show_capture_menu)
        header.addWidget(self.menu_button)
        layout.addLayout(header)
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
        self.capture_button = QPushButton("Tirar foto")
        self.capture_button.setIcon(_create_camera_icon(QColor("#FFFFFF")))
        self.capture_button.setIconSize(QSize(20, 20))
        self.capture_button.clicked.connect(self.capture_requested.emit)
        capture_row = QHBoxLayout()
        capture_row.setSpacing(8)
        capture_row.addWidget(self.capture_button, 1)
        self.area_visibility_button = QToolButton()
        self.area_visibility_button.setObjectName("areaVisibilityButton")
        self.area_visibility_button.setIconSize(QSize(24, 24))
        self.area_visibility_button.setAutoRaise(True)
        self.area_visibility_button.clicked.connect(
            lambda: self.area_visibility_requested.emit()
        )
        self.set_area_visible(True)
        capture_row.addWidget(self.area_visibility_button)
        layout.addLayout(capture_row)
        self.pages.addWidget(page)

    def _create_export_page(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 26, 28, 26)
        layout.setSpacing(16)
        title = QLabel("Exportar capturas")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        layout.addWidget(QLabel("Selecione o formato do arquivo:"))
        self.export_format = QComboBox()
        self.export_format.addItem("PDF", "pdf")
        self.export_format.addItem("ZIP", "zip")
        layout.addWidget(self.export_format)
        self.export_button = QPushButton("Exportar")
        self.export_button.setIcon(_create_export_icon(QColor("#FFFFFF")))
        self.export_button.setIconSize(QSize(20, 20))
        self.export_button.clicked.connect(self.export_action_requested.emit)
        layout.addWidget(self.export_button)
        back = QPushButton("Voltar")
        back.clicked.connect(self.return_to_capture_requested.emit)
        layout.addWidget(back)
        layout.addStretch()
        self.pages.addWidget(page)

    def _show_capture_menu(self) -> None:
        position = QPoint(
            self.menu_button.width() - self.capture_menu.sizeHint().width(),
            self.menu_button.height(),
        )
        self.capture_menu.popup(self.menu_button.mapToGlobal(position))

    def set_area_visible(self, visible: bool) -> None:
        self.area_visibility_button.setIcon(
            _create_eye_icon(visible, QColor("#1769AA"))
        )
        action = "Ocultar" if visible else "Mostrar"
        self.area_visibility_button.setToolTip(f"{action} área de captura")
        self.area_visibility_button.setAccessibleName(f"{action} área de captura")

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

    def show_export_status(self, destination: Path) -> None:
        self.statusBar().showMessage(f"Arquivo exportado: {destination}", 8000)

    def closeEvent(self, event) -> None:
        self.close_requested.emit()
        super().closeEvent(event)
