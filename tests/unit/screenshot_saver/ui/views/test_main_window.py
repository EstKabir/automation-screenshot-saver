import tomllib
from pathlib import Path

import pytest
from PySide6.QtCore import QPoint, QRect, Qt, QTimer
from PySide6.QtGui import QColor, QPalette
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QLabel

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


def test_destination_label_is_close_to_input_and_information_page_displays_details(
    application,
):
    window = MainWindow(PROJECT_VERSION, PROJECT_ROOT / "src/assets/images/ico.png", "")
    window.show()
    application.processEvents()

    configuration_page = window.pages.widget(MainWindow.CONFIGURATION_PAGE)
    label_bottom = window.destination_label.mapTo(
        configuration_page, QPoint(0, window.destination_label.height())
    ).y()
    input_top = window.directory_input.mapTo(configuration_page, QPoint(0, 0)).y()
    assert 0 <= input_top - label_bottom <= 6

    geometry = QRect(120, 80, 420, 260)
    directory = PROJECT_ROOT / "captures"
    window.set_information_details(directory, 7, geometry, "review")

    assert window.info_directory_value.text() == str(directory)
    assert window.info_capture_count_value.text() == "7"
    assert window.info_area_value.text() == "X: 120, Y: 80, largura: 420, altura: 260"
    assert window.info_suffix_value.text() == "review"
    assert window.info_version_value.text() == PROJECT_VERSION
    window.close()


@pytest.mark.parametrize("show_dialog", ["show_warning", "show_error"])
def test_message_dialog_text_is_readable_with_dark_system_palette(
    application, show_dialog
):
    original_palette = application.palette()
    dark_palette = QPalette(original_palette)
    dark_palette.setColor(QPalette.ColorRole.Window, QColor("#101010"))
    dark_palette.setColor(QPalette.ColorRole.WindowText, QColor("#101010"))
    application.setPalette(dark_palette)
    window = MainWindow(PROJECT_VERSION, PROJECT_ROOT / "src/assets/images/ico.png", "")
    colors = []

    def inspect_dialog():
        dialog = application.activeModalWidget()
        label = dialog.findChild(QLabel, "qt_msgbox_label")
        colors.extend(
            (
                dialog.palette().color(QPalette.ColorRole.Window),
                label.palette().color(QPalette.ColorRole.WindowText),
            )
        )
        dialog.accept()

    try:
        QTimer.singleShot(0, inspect_dialog)
        getattr(window, show_dialog)("Erro", "Mensagem de erro")
    finally:
        window.close()
        application.setPalette(original_palette)

    def luminance(color):
        components = [color.redF(), color.greenF(), color.blueF()]
        linear = [
            c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
            for c in components
        ]
        return sum(
            weight * component
            for weight, component in zip((0.2126, 0.7152, 0.0722), linear)
        )

    background, text = sorted(map(luminance, colors))
    assert (text + 0.05) / (background + 0.05) >= 4.5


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
    suffix_page = window.pages.widget(MainWindow.CAPTURE_PAGE)
    suffix_label_bottom = window.suffix_label.mapTo(
        suffix_page, QPoint(0, window.suffix_label.height())
    ).y()
    suffix_input_top = window.suffix_input.mapTo(suffix_page, QPoint(0, 0)).y()
    assert 0 <= suffix_input_top - suffix_label_bottom <= 6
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
    information_requests = []
    window.information_requested.connect(
        lambda: information_requests.append(True)
    )
    menu = window.capture_menu
    actions = menu.actions()
    assert len(actions) == 3
    assert actions[0].text() == "Configuração"
    assert not actions[0].icon().isNull()
    assert actions[1].text() == "Exportar"
    assert not actions[1].icon().isNull()
    assert actions[2].text() == "Informações"
    assert not actions[2].icon().isNull()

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
    actions[2].trigger()
    assert information_requests == [True]
    window.pages.setCurrentIndex(MainWindow.EXPORT_PAGE)
    assert window.export_format.count() == 2
    assert window.export_format.currentData() == "pdf"
    assert window.export_format.itemText(1) == "ZIP"
    assert window.export_format.itemData(1) == "zip"
    assert window.export_button.text() == "Exportar"
    assert not window.export_button.icon().isNull()
    window.close()


def test_capture_shortcut_and_tooltip_follow_button_state_and_page(application):
    icon_path = PROJECT_ROOT / "src" / "assets" / "images" / "ico.png"
    window = MainWindow(PROJECT_VERSION, icon_path, "")
    window.pages.setCurrentIndex(MainWindow.CAPTURE_PAGE)
    window.show()
    window.activateWindow()
    window.suffix_input.setFocus()
    application.processEvents()

    requests = []
    window.capture_requested.connect(lambda: requests.append(True))
    assert window.capture_button.toolTip() == "Tirar foto (Ctrl+Shift+S)"
    labels = [
        label.text()
        for label in window.pages.widget(MainWindow.CAPTURE_PAGE).findChildren(QLabel)
    ]
    assert not any(text.startswith(("Pasta:", "Arraste as bordas")) for text in labels)

    def press_shortcut():
        QTest.keyClick(
            window.focusWidget() or window,
            Qt.Key.Key_S,
            Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier,
        )
        QTest.qWait(150)

    press_shortcut()
    assert requests == [True]

    window.set_capture_in_progress(True)
    press_shortcut()
    assert requests == [True]

    window.set_capture_in_progress(False)
    for page in (MainWindow.CONFIGURATION_PAGE, MainWindow.EXPORT_PAGE):
        window.pages.setCurrentIndex(page)
        application.processEvents()
        press_shortcut()
        assert requests == [True]

    window.pages.setCurrentIndex(MainWindow.CAPTURE_PAGE)
    window.suffix_input.setFocus()
    application.processEvents()
    press_shortcut()
    assert requests == [True, True]
    window.close()
