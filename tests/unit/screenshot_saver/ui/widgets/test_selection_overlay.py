from PySide6.QtCore import QPoint, QPointF, QRect, QEvent, Qt
from PySide6.QtGui import QMouseEvent

from src.screenshot_saver.ui.widgets.selection_overlay import SelectionOverlay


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
        QEvent.Type.MouseButtonPress, (5, 50), (105, 150),
        Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton,
    ))
    overlay.mouseMoveEvent(mouse_event(
        QEvent.Type.MouseMove, (25, 80), (125, 180),
        Qt.MouseButton.NoButton, Qt.MouseButton.LeftButton,
    ))
    overlay.mouseReleaseEvent(mouse_event(
        QEvent.Type.MouseButtonRelease, (25, 80), (125, 180),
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


def test_overlay_mask_tracks_borders_and_resize(application):
    overlay = SelectionOverlay(QRect(100, 100, 200, 150))
    overlay.show()
    application.processEvents()

    def assert_mask(width, height):
        mask = overlay.mask()
        for point in (
            QPoint(0, height // 2),
            QPoint(width - 1, height // 2),
            QPoint(width // 2, 0),
            QPoint(width // 2, height - 1),
            QPoint(width - 1, height - 1),
            QPoint(11, height // 2),
        ):
            assert mask.contains(point)
        assert not mask.contains(QPoint(12, height // 2))
        assert not mask.contains(QPoint(width // 2, height // 2))

    assert_mask(200, 150)
    overlay.resize(230, 170)
    application.processEvents()
    assert_mask(230, 170)
    overlay.hide()
    overlay.show()
    application.processEvents()
    assert_mask(230, 170)
    overlay.close()


def test_overlay_mask_handles_small_geometry(application):
    overlay = SelectionOverlay(QRect(0, 0, 20, 20))
    assert overlay.mask().contains(QPoint(10, 10))
    overlay.close()
