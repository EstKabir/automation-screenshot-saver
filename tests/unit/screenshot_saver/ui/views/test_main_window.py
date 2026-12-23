import tomllib
from pathlib import Path

from PySide6.QtCore import QPoint

from src.screenshot_saver.ui.views.main_window import MainWindow


PROJECT_ROOT = Path(__file__).resolve().parents[5]
with (PROJECT_ROOT / "pyproject.toml").open("rb") as project_file:
    PROJECT_VERSION = tomllib.load(project_file)["project"]["version"]


def test_main_window_uses_project_version_icon_and_blue_yellow_style(application):
    icon_path = PROJECT_ROOT / "src" / "assets" / "images" / "ico.png"
    window = MainWindow(PROJECT_VERSION, icon_path, "")

    assert window.windowTitle() == f"Screenshot Saver v{PROJECT_VERSION}"
    assert not window.windowIcon().isNull()
    assert "#1769AA" in window.styleSheet()
    assert "#F4C542" in window.styleSheet()
    window.close()


def test_capture_page_has_camera_and_top_gear_controls(application):
    icon_path = PROJECT_ROOT / "src" / "assets" / "images" / "ico.png"
    window = MainWindow(PROJECT_VERSION, icon_path, "")
    window.pages.setCurrentIndex(MainWindow.CAPTURE_PAGE)
    window.show()
    application.processEvents()

    assert window.capture_button.text() == "Tirar foto"
    assert not window.capture_button.icon().isNull()
    assert not window.area_visibility_button.icon().isNull()
    assert window.area_visibility_button.accessibleName() == "Ocultar área de captura"
    assert window.settings_button.text() == ""
    assert not window.settings_button.icon().isNull()
    assert window.settings_button.accessibleName() == "Configurações"
    capture_page = window.pages.widget(MainWindow.CAPTURE_PAGE)
    assert window.settings_button.mapTo(capture_page, QPoint(0, 0)).y() < (
        window.capture_button.mapTo(capture_page, QPoint(0, 0)).y()
    )

    visibility_requests = []
    window.area_visibility_requested.connect(
        lambda: visibility_requests.append(True)
    )
    window.area_visibility_button.click()
    assert visibility_requests == [True]
    window.set_area_visible(False)
    assert window.area_visibility_button.accessibleName() == "Mostrar área de captura"

    configure_requests = []
    window.configure_requested.connect(lambda: configure_requests.append(True))
    window.settings_button.click()
    assert configure_requests == [True]
    window.close()
