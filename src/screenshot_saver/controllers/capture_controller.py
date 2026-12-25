from pathlib import Path

from mss.exception import ScreenShotError
from PySide6.QtCore import QRect, QTimer
from PySide6.QtGui import QGuiApplication

from ..domain.area import Area
from ..infrastructure.settings_store import Settings
from ..infrastructure.screenshot_storage import (
    screenshot_paths,
    validate_directory,
    validate_suffix,
)
from ..services.capture_service import capture_to_directory
from ..services.pdf_export_service import export_screenshots_to_pdf
from ..services.zip_export_service import export_directory_to_zip
from ..ui.views.main_window import MainWindow
from ..ui.widgets.selection_overlay import SelectionOverlay


def _geometry_fits_any_screen(geometry: QRect) -> bool:
    return any(
        screen.availableGeometry().contains(geometry)
        for screen in QGuiApplication.screens()
    )


class CaptureController:
    def __init__(self, view: MainWindow, settings: Settings) -> None:
        self.view = view
        self.settings = settings
        self.directory: Path | None = None
        self.overlay: SelectionOverlay | None = None
        self.area_visible = True
        self._capture_token: object | None = None
        view.browse_requested.connect(self._browse)
        view.start_capture_requested.connect(self._start_capture)
        view.capture_requested.connect(self._take_screenshot)
        view.area_visibility_requested.connect(self._toggle_area_visibility)
        view.configure_requested.connect(self._configure)
        view.export_requested.connect(self._open_export)
        view.information_requested.connect(self._show_information)
        view.export_action_requested.connect(self._export)
        view.return_to_capture_requested.connect(self._return_to_capture)
        view.close_requested.connect(self._close)
        view.suffix_input.editingFinished.connect(self._save_suffix)

    def restore_last_session(self) -> None:
        if self.view.directory_input.text().strip():
            self._start_capture()

    def _browse(self) -> None:
        directory = self.view.choose_directory()
        if directory:
            self.view.directory_input.setText(directory)

    def _start_capture(self) -> None:
        text = self.view.directory_input.text().strip()
        if not text:
            self.view.show_warning("Pasta inválida", "Selecione uma pasta existente.")
            return
        directory = Path(text).expanduser().resolve()
        try:
            validate_directory(directory)
            self.settings.set_directory(directory)
        except (OSError, ValueError) as error:
            self.view.show_warning("Pasta inválida", str(error))
            return

        self.directory = directory
        self.view.directory_input.setText(str(directory))
        self.view.set_area_visible(self.area_visible)
        if self.overlay is None:
            screen = self.view.screen()
            available = screen.availableGeometry()
            geometry = self.settings.last_selection_geometry()
            if geometry is None or not _geometry_fits_any_screen(geometry):
                width = min(400, available.width())
                height = min(300, available.height())
                geometry = QRect(0, 0, width, height)
                geometry.moveCenter(available.center())
            self.overlay = SelectionOverlay(geometry)
            self.overlay.geometryChanged.connect(self._save_selection_geometry)
        self.view.pages.setCurrentIndex(MainWindow.CAPTURE_PAGE)
        self.overlay.setVisible(self.area_visible)

    def _toggle_area_visibility(self) -> None:
        if self.overlay is None:
            return
        self.area_visible = not self.area_visible
        self.view.set_area_visible(self.area_visible)
        self.overlay.setVisible(self.area_visible)

    def _save_selection_geometry(self, geometry: QRect) -> None:
        try:
            self.settings.set_selection_geometry(geometry)
        except OSError as error:
            if self.overlay is not None:
                self.overlay.hide()
            self.view.show_warning(
                "Configuração não salva",
                f"Não foi possível salvar a posição e o tamanho da área: {error}",
            )
            if self.overlay is not None:
                self.overlay.show()

    def _configure(self) -> None:
        if self.overlay is not None:
            self.overlay.hide()
        self.view.pages.setCurrentIndex(MainWindow.CONFIGURATION_PAGE)

    def _open_export(self) -> None:
        if self.overlay is not None:
            self.overlay.hide()
        self.view.pages.setCurrentIndex(MainWindow.EXPORT_PAGE)

    def _show_information(self) -> None:
        if self.directory is None:
            self.view.show_error(
                "Erro ao carregar informações",
                "Selecione uma pasta antes de consultar as informações.",
            )
            return
        try:
            captures = screenshot_paths(self.directory)
            geometry = self.settings.last_selection_geometry()
        except (OSError, ValueError) as error:
            self.view.show_error("Erro ao carregar informações", str(error))
            return
        self.view.set_information_details(
            self.directory,
            len(captures),
            geometry,
            self.settings.last_suffix(),
        )
        if self.overlay is not None:
            self.overlay.hide()
        self.view.pages.setCurrentIndex(MainWindow.INFORMATION_PAGE)

    def _return_to_capture(self) -> None:
        self.view.pages.setCurrentIndex(MainWindow.CAPTURE_PAGE)
        if self.overlay is not None:
            self.overlay.setVisible(self.area_visible)

    def _export(self) -> None:
        if self.directory is None:
            self.view.show_error(
                "Erro ao exportar", "Selecione uma pasta antes de exportar."
            )
            return
        try:
            export_format = self.view.export_format.currentData()
            if export_format == "pdf":
                destination = export_screenshots_to_pdf(self.directory)
            elif export_format == "zip":
                destination = export_directory_to_zip(self.directory)
            else:
                raise ValueError(f"Formato de exportação inválido: {export_format}")
        except (OSError, ValueError, RuntimeError) as error:
            self.view.show_error("Erro ao exportar", str(error))
        else:
            self.view.show_export_status(destination)

    def _take_screenshot(self) -> None:
        if self.overlay is None or self.directory is None or self._capture_token is not None:
            return
        suffix = self.view.suffix_input.text()
        self._save_suffix()
        try:
            validate_suffix(suffix)
        except ValueError as error:
            self.view.show_warning("Sufixo inválido", str(error))
            return
        geometry = self.overlay.geometry()
        if self.view.frameGeometry().intersects(geometry):
            self._warn_capture_overlap()
            return
        area = Area(geometry.x(), geometry.y(), geometry.width(), geometry.height())
        token = object()
        self._capture_token = token
        self.view.set_capture_in_progress(True)
        self.overlay.hide()
        QGuiApplication.sync()
        QTimer.singleShot(300, lambda: self._finish_capture(area, suffix, token))

    def _warn_capture_overlap(self) -> None:
        self.view.show_warning(
            "Janela sobre a área",
            "Mova a janela do aplicativo para fora da área de captura e tente novamente.",
        )

    def _finish_capture(self, area: Area, suffix: str, token: object) -> None:
        if token is not self._capture_token:
            return
        error_message = None
        overlap = False
        try:
            geometry = QRect(area.left, area.top, area.width, area.height)
            if self.view.frameGeometry().intersects(geometry):
                overlap = True
            elif self.directory is None:
                raise ValueError("Selecione uma pasta antes de capturar.")
            else:
                destination = capture_to_directory(area, self.directory, suffix)
        except (OSError, ValueError, ScreenShotError) as error:
            error_message = str(error)
        finally:
            self._capture_token = None
            self.view.set_capture_in_progress(False)
            if self.overlay is not None:
                self.overlay.setVisible(self.area_visible)
        if overlap:
            self._warn_capture_overlap()
        elif error_message is not None:
            self.view.show_error("Erro ao capturar", error_message)
        else:
            self.view.show_capture_status(destination)

    def _close(self) -> None:
        self._capture_token = None
        self.view.set_capture_in_progress(False)
        self._save_suffix()
        if self.overlay is not None:
            self.overlay.close()

    def _save_suffix(self) -> None:
        try:
            self.settings.set_last_suffix(self.view.suffix_input.text())
        except OSError as error:
            self.view.show_warning(
                "Configuração não salva",
                f"Não foi possível salvar o sufixo: {error}",
            )
