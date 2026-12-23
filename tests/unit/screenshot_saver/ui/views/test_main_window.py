import tomllib
from pathlib import Path

from PySide6.QtWidgets import QPushButton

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


def test_capture_page_button_is_labeled_settings(application):
    icon_path = PROJECT_ROOT / "src" / "assets" / "images" / "ico.png"
    window = MainWindow(PROJECT_VERSION, icon_path, "")

    assert any(
        button.text() == "Configurações"
        for button in window.findChildren(QPushButton)
    )
    window.close()
