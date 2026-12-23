import tomllib
from pathlib import Path

from PySide6.QtCore import QRect, QTimer
from PySide6.QtWidgets import QMessageBox

from src.screenshot_saver.controllers import capture_controller
from src.screenshot_saver.ui.views.main_window import MainWindow

PROJECT_ROOT = Path(__file__).resolve().parents[4]
with (PROJECT_ROOT / "pyproject.toml").open("rb") as project_file:
    PROJECT_VERSION = tomllib.load(project_file)["project"]["version"]


class FakeSettings:
    def __init__(self, selection_geometry=None):
        self.directory = ""
        self.selection_geometry = selection_geometry

    def last_directory(self):
        return self.directory

    def set_directory(self, directory):
        self.directory = str(directory)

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
    window = MainWindow(PROJECT_VERSION, icon_path, settings.last_directory())
    controller = capture_controller.CaptureController(window, settings)
    return window, controller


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


def test_capture_hides_windows_and_restores_them(application, tmp_path, monkeypatch):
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

    def capture(area, directory, suffix):
        assert not window.isVisible()
        assert not controller.overlay.isVisible()
        assert directory == tmp_path
        assert suffix == "teste do arquivo"
        return directory / "000001_teste do arquivo.png"

    monkeypatch.setattr(capture_controller, "capture_to_directory", capture)
    controller._take_screenshot()
    assert not window.isVisible()
    callbacks[0]()
    assert window.isVisible()
    assert controller.overlay.isVisible()
    assert "000001_teste do arquivo.png" in window.statusBar().currentMessage()
    assert window.suffix_input.text() == "teste do arquivo"
    controller._configure()
    assert not controller.overlay.isVisible()
    assert window.pages.currentIndex() == 0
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
