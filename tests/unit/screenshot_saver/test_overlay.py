from PySide6.QtCore import QPointF, QRect, QEvent, Qt
from PySide6.QtGui import QMouseEvent

from src.screenshot_saver.overlay import SelectionOverlay


def mouse_event(kind, local, global_position, button, buttons):
    return QMouseEvent(
        kind,
        QPointF(*local),
        QPointF(*global_position),
        button,
        buttons,
        Qt.KeyboardModifier.NoModifier,
    )


def test_overlay_moves_and_resizes(application):
    overlay = SelectionOverlay(QRect(100, 100, 200, 150))
    changed_geometries = []
    overlay.geometryChanged.connect(changed_geometries.append)
    overlay.mousePressEvent(mouse_event(
        QEvent.Type.MouseButtonPress, (50, 50), (150, 150),
        Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton,
    ))
    overlay.mouseMoveEvent(mouse_event(
        QEvent.Type.MouseMove, (70, 80), (170, 180),
        Qt.MouseButton.NoButton, Qt.MouseButton.LeftButton,
    ))
    overlay.mouseReleaseEvent(mouse_event(
        QEvent.Type.MouseButtonRelease, (70, 80), (170, 180),
        Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton,
    ))
    assert overlay.geometry().topLeft().x() == 120
    assert overlay.geometry().topLeft().y() == 130
    assert changed_geometries == [QRect(120, 130, 200, 150)]

    overlay.mousePressEvent(mouse_event(
        QEvent.Type.MouseButtonPress, (199, 149), (319, 279),
        Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton,
    ))
    overlay.mouseMoveEvent(mouse_event(
        QEvent.Type.MouseMove, (229, 169), (349, 299),
        Qt.MouseButton.NoButton, Qt.MouseButton.LeftButton,
    ))
    overlay.mouseReleaseEvent(mouse_event(
        QEvent.Type.MouseButtonRelease, (229, 169), (349, 299),
        Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton,
    ))
    assert overlay.size().width() == 230
    assert overlay.size().height() == 170
    assert changed_geometries[-1] == QRect(120, 130, 230, 170)
    overlay.close()
