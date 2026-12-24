import tomllib
from pathlib import Path

from PySide6.QtCore import QPoint, Qt
from PySide6.QtTest import QTest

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


def test_capture_page_has_camera_and_top_menu_controls(application):
    icon_path = PROJECT_ROOT / "src" / "assets" / "images" / "ico.png"
    window = MainWindow(PROJECT_VERSION, icon_path, "")
    window.pages.setCurrentIndex(MainWindow.CAPTURE_PAGE)
    window.move(100, 100)
    window.show()
    application.processEvents()

    assert window.capture_button.text() == "Tirar foto"
    assert not window.capture_button.icon().isNull()
    assert not window.area_visibility_button.icon().isNull()
    assert window.area_visibility_button.accessibleName() == "Ocultar área de captura"
    assert window.menu_button.text() == ""
    assert not window.menu_button.icon().isNull()
    assert window.menu_button.accessibleName() == "Menu"
    capture_page = window.pages.widget(MainWindow.CAPTURE_PAGE)
    assert window.menu_button.mapTo(capture_page, QPoint(0, 0)).y() < (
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
    export_requests = []
    window.export_requested.connect(lambda: export_requests.append(True))
    menu = window.capture_menu
    actions = menu.actions()
    assert len(actions) == 2
    assert actions[0].text() == "Configuração"
    assert not actions[0].icon().isNull()
    assert actions[1].text() == "Exportar"
    assert not actions[1].icon().isNull()

    QTest.mouseClick(window.menu_button, Qt.MouseButton.LeftButton)
    assert menu.isVisible()
    button_origin = window.menu_button.mapToGlobal(QPoint(0, 0))
    window_origin = window.mapToGlobal(QPoint(0, 0))
    assert menu.pos().x() + menu.width() == button_origin.x() + window.menu_button.width()
    assert menu.pos().y() == button_origin.y() + window.menu_button.height()
    assert menu.pos().x() >= window_origin.x()
    assert menu.pos().x() + menu.width() <= window_origin.x() + window.width()
    assert configure_requests == []
    QTest.mouseClick(
        menu, Qt.MouseButton.LeftButton, pos=menu.actionGeometry(actions[0]).center()
    )
    assert configure_requests == [True]

    window.menu_button.setFocus()
    QTest.keyClick(window.menu_button, Qt.Key.Key_Space)
    assert menu.isVisible()
    menu.setActiveAction(actions[0])
    QTest.keyClick(menu, Qt.Key.Key_Return)
    assert configure_requests == [True, True]

    actions[1].trigger()
    assert export_requests == [True]
    window.pages.setCurrentIndex(MainWindow.EXPORT_PAGE)
    assert window.export_format.count() == 2
    assert window.export_format.currentData() == "pdf"
    assert window.export_format.itemText(1) == "ZIP"
    assert window.export_format.itemData(1) == "zip"
    assert window.export_button.text() == "Exportar"
    assert not window.export_button.icon().isNull()
    window.close()
