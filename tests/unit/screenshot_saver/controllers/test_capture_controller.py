import tomllib
from pathlib import Path

from PySide6.QtCore import QRect, QTimer
from PySide6.QtWidgets import QMessageBox

from src.screenshot_saver.controllers import capture_controller
from src.screenshot_saver.domain.area import Area
from src.screenshot_saver.ui.views.main_window import MainWindow

PROJECT_ROOT = Path(__file__).resolve().parents[4]
with (PROJECT_ROOT / "pyproject.toml").open("rb") as project_file:
    PROJECT_VERSION = tomllib.load(project_file)["project"]["version"]


class FakeSettings:
    def __init__(self, selection_geometry=None, directory="", suffix=""):
        self.directory = directory
        self.suffix = suffix
        self.selection_geometry = selection_geometry

    def last_directory(self):
        return self.directory

    def last_suffix(self):
        return self.suffix

    def set_directory(self, directory):
        self.directory = str(directory)

    def set_last_suffix(self, suffix):
        self.suffix = suffix

    def last_selection_geometry(self):
        return self.selection_geometry

    def set_selection_geometry(self, geometry):
        self.selection_geometry = QRect(geometry)


class FakeScreen:
    def __init__(self, available_geometry):
        self._available_geometry = available_geometry

    def availableGeometry(self):
        return self._available_geometry


def create_window(settings):
    icon_path = PROJECT_ROOT / "src" / "assets" / "images" / "ico.png"
    window = MainWindow(
        PROJECT_VERSION, icon_path, settings.last_directory(), settings.last_suffix()
    )
    window.move(1500, 0)
    controller = capture_controller.CaptureController(window, settings)
    return window, controller


def test_saved_directory_opens_capture_page_and_restores_suffix(
    application, tmp_path, monkeypatch
):
    settings = FakeSettings(directory=str(tmp_path), suffix="último")
    window, controller = create_window(settings)
    monkeypatch.setattr(window, "screen", lambda: FakeScreen(QRect(0, 0, 800, 600)))
    monkeypatch.setattr(capture_controller, "_geometry_fits_any_screen", lambda geometry: False)
    window.show()

    controller.restore_last_session()

    assert window.pages.currentIndex() == MainWindow.CAPTURE_PAGE
    assert controller.overlay.isVisible()
    assert window.suffix_input.text() == "último"
    assert controller.directory == tmp_path
    window.close()


def test_missing_saved_directory_warns_and_stays_on_configuration(
    application, tmp_path, monkeypatch
):
    settings = FakeSettings(directory=str(tmp_path / "removed"))
    window, controller = create_window(settings)
    warnings = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: warnings.append(args))

    controller.restore_last_session()

    assert window.pages.currentIndex() == MainWindow.CONFIGURATION_PAGE
    assert controller.overlay is None
    assert window.directory_input.text() == str(tmp_path / "removed")
    assert warnings and "Pasta inválida" in warnings[0][1]
    window.close()


def test_suffix_is_saved_when_editing_finishes(application):
    settings = FakeSettings()
    window, _ = create_window(settings)
    window.suffix_input.setText("nome novo")

    window.suffix_input.editingFinished.emit()

    assert settings.suffix == "nome novo"
    window.close()


def test_export_menu_opens_screen_and_exports_current_directory(
    application, tmp_path, monkeypatch
):
    settings = FakeSettings()
    window, controller = create_window(settings)
    controller.directory = tmp_path
    exported = []
    destination = tmp_path / "screenshot-saver-export.pdf"
    monkeypatch.setattr(
        capture_controller,
        "export_screenshots_to_pdf",
        lambda directory: exported.append(directory) or destination,
    )

    window.export_requested.emit()

    assert window.pages.currentIndex() == MainWindow.EXPORT_PAGE
    assert window.export_format.currentData() == "pdf"
    window.export_button.click()
    assert exported == [tmp_path]
    assert str(destination) in window.statusBar().currentMessage()

    window.return_to_capture_requested.emit()
    assert window.pages.currentIndex() == MainWindow.CAPTURE_PAGE
    window.close()


def test_zip_export_uses_selected_format_and_reports_destination(
    application, tmp_path, monkeypatch
):
    settings = FakeSettings()
    window, controller = create_window(settings)
    controller.directory = tmp_path
    exported = []
    destination = tmp_path / "screenshot-saver-export.zip"
    monkeypatch.setattr(
        capture_controller,
        "export_directory_to_zip",
        lambda directory: exported.append(directory) or destination,
    )
    window.export_format.setCurrentIndex(1)

    controller._export()

    assert exported == [tmp_path]
    assert str(destination) in window.statusBar().currentMessage()
    window.close()


def test_information_page_shows_folder_capture_count_saved_area_and_suffix(
    application, tmp_path
):
    (tmp_path / "000001.png").touch()
    (tmp_path / "000004_review.png").touch()
    (tmp_path / "notes.png").touch()
    geometry = QRect(120, 80, 420, 260)
    settings = FakeSettings(
        selection_geometry=geometry,
        directory=str(tmp_path),
        suffix="review",
    )
    window, controller = create_window(settings)
    controller.directory = tmp_path

    window.information_requested.emit()

    assert window.pages.currentIndex() == MainWindow.INFORMATION_PAGE
    assert window.info_directory_value.text() == str(tmp_path)
    assert window.info_capture_count_value.text() == "2"
    assert window.info_area_value.text() == "X: 120, Y: 80, largura: 420, altura: 260"
    assert window.info_suffix_value.text() == "review"
    assert window.info_version_value.text() == PROJECT_VERSION

    window.return_to_capture_requested.emit()
    assert window.pages.currentIndex() == MainWindow.CAPTURE_PAGE
    window.close()


def test_information_page_reports_folder_read_error(
    application, tmp_path, monkeypatch
):
    settings = FakeSettings()
    window, controller = create_window(settings)
    controller.directory = tmp_path
    errors = []

    def fail_listing(directory):
        raise PermissionError("sem permissão")

    monkeypatch.setattr(capture_controller, "screenshot_paths", fail_listing)
    monkeypatch.setattr(window, "show_error", lambda *args: errors.append(args))

    window.information_requested.emit()

    assert errors == [("Erro ao carregar informações", "sem permissão")]
    assert window.pages.currentIndex() == MainWindow.CONFIGURATION_PAGE
    window.close()


def test_export_failures_are_shown_to_user(application, tmp_path, monkeypatch):
    window, controller = create_window(FakeSettings())
    controller.directory = tmp_path
    errors = []

    def fail_export(directory):
        raise ValueError("falha na exportação")

    monkeypatch.setattr(capture_controller, "export_screenshots_to_pdf", fail_export)
    monkeypatch.setattr(window, "show_error", lambda *args: errors.append(args))

    controller._export()

    assert errors == [("Erro ao exportar", "falha na exportação")]
    window.close()


def test_suffix_is_saved_when_window_closes(application):
    settings = FakeSettings()
    window, _ = create_window(settings)
    window.suffix_input.setText("salvar ao fechar")

    window.close()

    assert settings.suffix == "salvar ao fechar"


def test_saved_selection_geometry_is_restored_and_saved_on_change(
    application, tmp_path, monkeypatch
):
    saved_geometry = QRect(100, 120, 240, 180)
    settings = FakeSettings(saved_geometry)
    window, controller = create_window(settings)
    monkeypatch.setattr(window, "screen", lambda: FakeScreen(QRect(0, 0, 800, 600)))
    monkeypatch.setattr(capture_controller, "_geometry_fits_any_screen", lambda geometry: True)
    window.directory_input.setText(str(tmp_path))

    controller._start_capture()

    assert controller.overlay.geometry() == saved_geometry
    changed_geometry = QRect(200, 150, 320, 240)
    controller.overlay.geometryChanged.emit(changed_geometry)
    assert settings.selection_geometry == changed_geometry
    window.close()


def test_invalid_saved_selection_geometry_uses_centered_default(
    application, tmp_path, monkeypatch
):
    settings = FakeSettings(QRect(-900, 0, 400, 300))
    window, controller = create_window(settings)
    available_geometry = QRect(100, 50, 800, 600)
    monkeypatch.setattr(window, "screen", lambda: FakeScreen(available_geometry))
    monkeypatch.setattr(capture_controller, "_geometry_fits_any_screen", lambda geometry: False)
    window.directory_input.setText(str(tmp_path))

    controller._start_capture()

    assert controller.overlay.geometry() == QRect(300, 200, 400, 300)
    window.close()


def test_capture_keeps_window_visible_and_restores_controls(application, tmp_path, monkeypatch):
    settings = FakeSettings()
    window, controller = create_window(settings)
    window.show()
    window.directory_input.setText(str(tmp_path))
    controller._start_capture()
    assert window.pages.currentIndex() == 1
    assert controller.overlay.isVisible()
    assert settings.directory == str(tmp_path)

    callbacks = []
    monkeypatch.setattr(QTimer, "singleShot", lambda delay, callback: callbacks.append(callback))

    window.suffix_input.setText("teste do arquivo")
    original_position = window.pos()

    def capture(area, directory, suffix):
        assert window.isVisible()
        assert not window.capture_button.isEnabled()
        assert not controller.overlay.isVisible()
        assert directory == tmp_path
        assert suffix == "teste do arquivo"
        return directory / "000001_teste do arquivo.png"

    monkeypatch.setattr(capture_controller, "capture_to_directory", capture)
    controller._take_screenshot()
    assert settings.suffix == "teste do arquivo"
    assert window.isVisible()
    assert window.capture_button.text() == "Capturando..."
    assert not window.capture_button.isEnabled()
    assert not window.menu_button.isEnabled()
    assert not window.area_visibility_button.isEnabled()
    assert not window.suffix_input.isEnabled()
    controller._take_screenshot()
    assert len(callbacks) == 1
    callbacks[0]()
    assert window.isVisible()
    assert window.pos() == original_position
    assert window.capture_button.text() == "Tirar foto"
    assert window.capture_button.isEnabled()
    assert window.menu_button.isEnabled()
    assert window.area_visibility_button.isEnabled()
    assert window.suffix_input.isEnabled()
    assert controller.overlay.isVisible()
    assert "000001_teste do arquivo.png" in window.statusBar().currentMessage()
    assert window.suffix_input.text() == "teste do arquivo"
    controller._configure()
    assert not controller.overlay.isVisible()
    assert window.pages.currentIndex() == 0
    window.close()


def test_hidden_overlay_keeps_geometry_for_capture_and_settings_return(
    application, tmp_path, monkeypatch
):
    settings = FakeSettings()
    window, controller = create_window(settings)
    window.show()
    window.directory_input.setText(str(tmp_path))
    monkeypatch.setattr(
        window, "screen", lambda: FakeScreen(QRect(0, 0, 800, 600))
    )
    monkeypatch.setattr(
        capture_controller, "_geometry_fits_any_screen", lambda geometry: False
    )
    controller._start_capture()
    target_geometry = QRect(120, 140, 260, 180)
    controller.overlay.setGeometry(target_geometry)
    callbacks = []
    captured_areas = []
    monkeypatch.setattr(
        QTimer, "singleShot", lambda delay, callback: callbacks.append(callback)
    )

    def capture(area, directory, suffix):
        assert not controller.overlay.isVisible()
        captured_areas.append(area)
        return directory / "000001.png"

    monkeypatch.setattr(capture_controller, "capture_to_directory", capture)
    window.area_visibility_button.click()

    assert not controller.area_visible
    assert not controller.overlay.isVisible()
    controller._take_screenshot()
    callbacks[0]()

    assert captured_areas == [
        Area(
            target_geometry.x(),
            target_geometry.y(),
            target_geometry.width(),
            target_geometry.height(),
        )
    ]
    assert not controller.overlay.isVisible()

    controller._configure()
    controller._start_capture()
    assert not controller.overlay.isVisible()
    assert controller.overlay.geometry() == target_geometry

    window.area_visibility_button.click()
    assert controller.area_visible
    assert controller.overlay.isVisible()
    window.close()


def test_capture_uses_suffix_from_when_button_was_pressed(application, tmp_path, monkeypatch):
    window, controller = create_window(FakeSettings())
    window.show()
    window.directory_input.setText(str(tmp_path))
    controller._start_capture()
    window.suffix_input.setText("original")
    callbacks = []
    suffixes = []
    monkeypatch.setattr(QTimer, "singleShot", lambda delay, callback: callbacks.append(callback))

    def capture(area, directory, suffix):
        suffixes.append(suffix)
        return directory / "000001_original.png"

    monkeypatch.setattr(capture_controller, "capture_to_directory", capture)
    controller._take_screenshot()
    window.suffix_input.setText("alterado")
    callbacks[0]()

    assert suffixes == ["original"]
    window.close()


def test_capture_error_is_reported_and_windows_restored(application, tmp_path, monkeypatch):
    window, controller = create_window(FakeSettings())
    window.show()
    window.directory_input.setText(str(tmp_path))
    controller._start_capture()
    callbacks = []
    errors = []
    monkeypatch.setattr(QTimer, "singleShot", lambda delay, callback: callbacks.append(callback))
    def show_error(*args):
        assert window.isVisible()
        assert controller.overlay.isVisible()
        assert window.capture_button.isEnabled()
        assert window.capture_button.text() == "Tirar foto"
        errors.append(args)

    monkeypatch.setattr(QMessageBox, "critical", show_error)

    def fail(area, directory: Path, suffix):
        raise PermissionError("sem permissão")

    monkeypatch.setattr(capture_controller, "capture_to_directory", fail)
    controller._take_screenshot()
    callbacks[0]()
    assert window.isVisible()
    assert controller.overlay.isVisible()
    assert "sem permissão" in errors[0][2]
    window.close()


def test_invalid_suffix_prevents_capture(application, tmp_path, monkeypatch):
    window, controller = create_window(FakeSettings())
    window.show()
    window.directory_input.setText(str(tmp_path))
    controller._start_capture()
    window.suffix_input.setText("pasta/arquivo")
    warnings = []
    callbacks = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: warnings.append(args))
    monkeypatch.setattr(QTimer, "singleShot", lambda delay, callback: callbacks.append(callback))

    controller._take_screenshot()

    assert warnings and "sufixo" in warnings[0][2]
    assert not callbacks
    assert window.isVisible()
    assert controller.overlay.isVisible()
    window.close()


def test_capture_rejects_overlap_with_window_frame(application, tmp_path, monkeypatch):
    window, controller = create_window(FakeSettings())
    window.show()
    window.directory_input.setText(str(tmp_path))
    controller._start_capture()
    controller.overlay.setGeometry(QRect(100, 100, 200, 200))
    monkeypatch.setattr(window, "frameGeometry", lambda: QRect(290, 100, 100, 100))
    monkeypatch.setattr(window, "geometry", lambda: QRect(300, 100, 90, 100))
    warnings = []
    callbacks = []
    monkeypatch.setattr(window, "show_warning", lambda *args: warnings.append(args))
    monkeypatch.setattr(QTimer, "singleShot", lambda delay, callback: callbacks.append(callback))

    controller._take_screenshot()

    assert not window.geometry().intersects(controller.overlay.geometry())
    assert warnings and "Mova" in warnings[0][1]
    assert not callbacks
    assert window.isVisible()
    assert window.capture_button.isEnabled()
    assert controller.overlay.isVisible()
    window.close()


def test_capture_rechecks_overlap_after_delay(application, tmp_path, monkeypatch):
    window, controller = create_window(FakeSettings())
    window.show()
    window.directory_input.setText(str(tmp_path))
    controller._start_capture()
    controller.overlay.setGeometry(QRect(100, 100, 200, 200))
    frame = QRect(500, 100, 100, 100)
    monkeypatch.setattr(window, "frameGeometry", lambda: frame)
    warnings, callbacks, captures = [], [], []
    monkeypatch.setattr(window, "show_warning", lambda *args: warnings.append(args))
    monkeypatch.setattr(QTimer, "singleShot", lambda delay, callback: callbacks.append(callback))
    monkeypatch.setattr(
        capture_controller, "capture_to_directory", lambda *args: captures.append(args)
    )

    controller._take_screenshot()
    frame.moveTo(290, 100)
    callbacks[0]()

    assert warnings and "Mova" in warnings[0][1]
    assert not captures
    assert window.capture_button.isEnabled()
    assert window.capture_button.text() == "Tirar foto"
    assert controller.overlay.isVisible()
    window.close()


def test_closing_during_capture_cancels_pending_callback(application, tmp_path, monkeypatch):
    window, controller = create_window(FakeSettings())
    window.show()
    window.directory_input.setText(str(tmp_path))
    controller._start_capture()
    callbacks, captures = [], []
    monkeypatch.setattr(QTimer, "singleShot", lambda delay, callback: callbacks.append(callback))
    monkeypatch.setattr(
        capture_controller, "capture_to_directory", lambda *args: captures.append(args)
    )

    controller._take_screenshot()
    window.close()
    callbacks[0]()

    assert not captures
    assert not window.isVisible()
    assert not controller.overlay.isVisible()


def test_invalid_directory_stays_on_configuration(application, tmp_path, monkeypatch):
    window, controller = create_window(FakeSettings())
    warnings = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: warnings.append(args))
    window.directory_input.setText(str(tmp_path / "missing"))
    controller._start_capture()
    assert window.pages.currentIndex() == 0
    assert controller.overlay is None
    assert warnings
    window.close()
