from PySide6.QtCore import QPoint, QRect, Qt, Signal
from PySide6.QtGui import QColor, QMouseEvent, QPainter, QPen, QRegion, QResizeEvent
from PySide6.QtWidgets import QWidget


class SelectionOverlay(QWidget):
    geometryChanged = Signal(QRect)

    MIN_SIZE = 40
    HANDLE_SIZE = 12
    BORDER_SIZE = 12

    def __init__(self, geometry: QRect) -> None:
        super().__init__(
            None,
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMouseTracking(True)
        self.setGeometry(geometry)
        self._start_position: QPoint | None = None
        self._start_geometry = QRect()
        self._resize = False
        self._update_mask()

    def _update_mask(self) -> None:
        region = QRegion(self.rect())
        inner = self.rect().adjusted(
            self.BORDER_SIZE, self.BORDER_SIZE, -self.BORDER_SIZE, -self.BORDER_SIZE
        )
        if inner.isValid():
            region = region.subtracted(QRegion(inner))
        self.setMask(region)

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._update_mask()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setPen(QPen(QColor("#00aaff"), 3))
        painter.drawRect(self.rect().adjusted(2, 2, -2, -2))
        painter.fillRect(
            self.width() - self.HANDLE_SIZE,
            self.height() - self.HANDLE_SIZE,
            self.HANDLE_SIZE,
            self.HANDLE_SIZE,
            QColor("#00aaff"),
        )

    def _over_handle(self, position: QPoint) -> bool:
        return (
            position.x() >= self.width() - self.HANDLE_SIZE
            and position.y() >= self.height() - self.HANDLE_SIZE
        )

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._start_position = event.globalPosition().toPoint()
            self._start_geometry = self.geometry()
            self._resize = self._over_handle(event.position().toPoint())
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._start_position is None:
            cursor = (
                Qt.CursorShape.SizeFDiagCursor
                if self._over_handle(event.position().toPoint())
                else Qt.CursorShape.SizeAllCursor
            )
            self.setCursor(cursor)
            return
        delta = event.globalPosition().toPoint() - self._start_position
        if self._resize:
            self.resize(
                max(self.MIN_SIZE, self._start_geometry.width() + delta.x()),
                max(self.MIN_SIZE, self._start_geometry.height() + delta.y()),
            )
        else:
            self.move(self._start_geometry.topLeft() + delta)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            geometry_changed = (
                self._start_position is not None and self.geometry() != self._start_geometry
            )
            self._start_position = None
            if geometry_changed:
                self.geometryChanged.emit(self.geometry())
            event.accept()
