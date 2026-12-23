from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QMessageBox

from src.screenshot_saver import app


class FakeSettings:
    def __init__(self):
        self.directory = ""

    def last_directory(self):
        return self.directory

    def set_directory(self, directory):
        self.directory = str(directory)


def test_capture_hides_windows_and_restores_them(application, tmp_path, monkeypatch):
    settings = FakeSettings()
    window = app.MainWindow(settings)
    window.show()
    window.directory_input.setText(str(tmp_path))
    window._start_capture()
    assert window.pages.currentIndex() == 1
    assert window.overlay.isVisible()
    assert settings.directory == str(tmp_path)

    callbacks = []
    monkeypatch.setattr(QTimer, "singleShot", lambda delay, callback: callbacks.append(callback))

    def capture(area, directory):
        assert not window.isVisible()
        assert not window.overlay.isVisible()
        assert directory == tmp_path
        return directory / "000001.png"

    monkeypatch.setattr(app, "capture_to_directory", capture)
    window._take_screenshot()
    assert not window.isVisible()
    callbacks[0]()
    assert window.isVisible()
    assert window.overlay.isVisible()
    assert "000001.png" in window.statusBar().currentMessage()
    window._configure()
    assert not window.overlay.isVisible()
    assert window.pages.currentIndex() == 0
    window.close()


def test_capture_error_is_reported_and_windows_restored(application, tmp_path, monkeypatch):
    window = app.MainWindow(FakeSettings())
    window.show()
    window.directory_input.setText(str(tmp_path))
    window._start_capture()
    callbacks = []
    errors = []
    monkeypatch.setattr(QTimer, "singleShot", lambda delay, callback: callbacks.append(callback))
    def show_error(*args):
        assert window.isVisible()
        assert window.overlay.isVisible()
        errors.append(args)

    monkeypatch.setattr(QMessageBox, "critical", show_error)

    def fail(area, directory: Path):
        raise PermissionError("sem permissão")

    monkeypatch.setattr(app, "capture_to_directory", fail)
    window._take_screenshot()
    callbacks[0]()
    assert window.isVisible()
    assert window.overlay.isVisible()
    assert "sem permissão" in errors[0][2]
    window.close()


def test_invalid_directory_stays_on_configuration(application, tmp_path, monkeypatch):
    window = app.MainWindow(FakeSettings())
    warnings = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: warnings.append(args))
    window.directory_input.setText(str(tmp_path / "missing"))
    window._start_capture()
    assert window.pages.currentIndex() == 0
    assert window.overlay is None
    assert warnings
    window.close()
