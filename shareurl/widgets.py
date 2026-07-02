"""Custom widgets for the redesigned UI: toggle switch, pulsing status dot,
spinner, frameless title bar, and the QR placeholder glyph."""

from PySide6.QtCore import (
    Property,
    QEasingCurve,
    QPropertyAnimation,
    QRectF,
    Qt,
    QTimer,
    QVariantAnimation,
    Signal,
)
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QAbstractButton,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QWidget,
)

from . import theme
from .util import find_asset

_LOGO_CACHE: dict[int, QPixmap] = {}


def logo_pixmap(size: int) -> QPixmap:
    """App logo at the requested size.

    Prefers the user's artwork (assets/icon.png), scaled smoothly; falls back
    to the programmatic glyph if the asset is missing. Cached per size.
    """
    if size in _LOGO_CACHE:
        return _LOGO_CACHE[size]
    asset = find_asset("icon.png")
    pm: QPixmap | None = None
    if asset is not None:
        loaded = QPixmap(str(asset))
        if not loaded.isNull():
            pm = loaded.scaled(
                size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
    if pm is None:
        pm = make_logo_pixmap(size)
    _LOGO_CACHE[size] = pm
    return pm


def make_logo_pixmap(size: int) -> QPixmap:
    """Orange rounded square with a white chain-link glyph (fallback logo)."""
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    s = size / 24.0  # design grid 24x24
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(theme.ACCENT))
    p.drawRoundedRect(QRectF(0, 0, size, size), 6 * s, 6 * s)
    pen = QPen(QColor("#FFFFFF"), 2.2 * s, Qt.SolidLine, Qt.RoundCap)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    # Two overlapping rounded rects rotated 45° ≈ chain link.
    for offset in (-2.6, 2.6):
        p.save()
        p.translate(size / 2, size / 2)
        p.rotate(-45)
        p.drawRoundedRect(QRectF(-5.4 * s + offset * s, -3.0 * s, 10.8 * s, 6.0 * s), 3 * s, 3 * s)
        p.restore()
    p.end()
    return pm


class ToggleSwitch(QAbstractButton):
    """iOS-style toggle: 40x22 pill, accent when on, animated knob."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(40, 22)
        self._knob_x = 2.0
        self._anim = QPropertyAnimation(self, b"knobX", self)
        self._anim.setDuration(150)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self.toggled.connect(self._animate)

    def _animate(self, checked: bool) -> None:
        self._anim.stop()
        self._anim.setEndValue(20.0 if checked else 2.0)
        self._anim.start()

    def setChecked(self, checked: bool) -> None:  # keep knob in sync on non-user set
        super().setChecked(checked)
        self._knob_x = 20.0 if checked else 2.0
        self.update()

    def _get_knob_x(self) -> float:
        return self._knob_x

    def _set_knob_x(self, x: float) -> None:
        self._knob_x = x
        self.update()

    knobX = Property(float, _get_knob_x, _set_knob_x)

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(theme.ACCENT if self.isChecked() else theme.TOGGLE_OFF))
        p.drawRoundedRect(QRectF(0, 0, 40, 22), 11, 11)
        p.setBrush(QColor(theme.KNOB))
        p.drawEllipse(QRectF(self._knob_x, 2, 18, 18))
        p.end()


class PulseDot(QWidget):
    """8px status dot; optionally pulses opacity 1 → 0.3 → 1 (1.6 s loop)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(8, 8)
        self._color = QColor(theme.DOT_STOPPED)
        self._opacity = 1.0
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(1600)
        self._anim.setStartValue(1.0)
        self._anim.setKeyValueAt(0.5, 0.3)
        self._anim.setEndValue(1.0)
        self._anim.setLoopCount(-1)
        self._anim.valueChanged.connect(self._on_value)

    def _on_value(self, value) -> None:
        self._opacity = float(value)
        self.update()

    def set_state(self, color: str, pulsing: bool) -> None:
        self._color = QColor(color)
        if pulsing and self._anim.state() != QVariantAnimation.Running:
            self._anim.start()
        elif not pulsing:
            self._anim.stop()
            self._opacity = 1.0
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setOpacity(self._opacity)
        p.setPen(Qt.NoPen)
        p.setBrush(self._color)
        p.drawEllipse(0, 0, 8, 8)
        p.end()


class Spinner(QWidget):
    """Rotating arc: dark ring with an accent quarter, 0.8 s per revolution."""

    def __init__(self, size: int = 28, line_width: int = 3, parent=None):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self._size = size
        self._line = line_width
        self._angle = 0
        self._timer = QTimer(self)
        self._timer.setInterval(30)
        self._timer.timeout.connect(self._rotate)

    def _rotate(self) -> None:
        self._angle = (self._angle + 14) % 360
        self.update()

    def showEvent(self, event) -> None:
        self._timer.start()
        super().showEvent(event)

    def hideEvent(self, event) -> None:
        self._timer.stop()
        super().hideEvent(event)

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(
            self._line / 2, self._line / 2,
            self._size - self._line, self._size - self._line,
        )
        p.setPen(QPen(QColor(theme.BORDER_WINDOW), self._line))
        p.drawEllipse(rect)
        p.setPen(QPen(QColor(theme.ACCENT), self._line, Qt.SolidLine, Qt.RoundCap))
        p.drawArc(rect, -self._angle * 16, 90 * 16)
        p.end()


class QRGlyph(QWidget):
    """Faint QR-corners glyph shown in the empty placeholder (44x44)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(44, 44)

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        s = 44 / 24.0
        pen = QPen(QColor(theme.TEXT_GHOST), 1.6 * s * 0.55)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        for x, y in ((3, 3), (14, 3), (3, 14)):
            p.drawRoundedRect(QRectF(x * s, y * s, 7 * s, 7 * s), 1 * s, 1 * s)
        p.setBrush(QColor(theme.TEXT_GHOST))
        p.setPen(Qt.NoPen)
        p.drawRect(QRectF(14 * s, 14 * s, 3 * s, 3 * s))
        p.drawRect(QRectF(18 * s, 18 * s, 3 * s, 3 * s))
        p.end()


class StatusPill(QFrame):
    """Rounded pill with a PulseDot and a text label."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("pill")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(8)
        self.dot = PulseDot()
        self.label = QLabel("")
        self.label.setObjectName("pillText")
        layout.addWidget(self.dot)
        layout.addWidget(self.label)

    def set_state(self, text: str, color: str, pulsing: bool = False) -> None:
        self.label.setText(text)
        self.dot.set_state(color, pulsing)


class TitleBar(QWidget):
    """Custom frameless title bar: logo, title, subtitle, min/max/close."""

    minimize_clicked = Signal()
    close_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("titleBar")
        self.setFixedHeight(46)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 0, 6, 0)
        layout.setSpacing(10)

        logo = QLabel()
        logo.setPixmap(logo_pixmap(22))
        logo.setFixedSize(22, 22)
        layout.addWidget(logo)

        self.title_label = QLabel("ShareURL")
        self.title_label.setObjectName("titleText")
        layout.addWidget(self.title_label)

        self.subtitle_label = QLabel("")
        self.subtitle_label.setObjectName("subtitleText")
        layout.addWidget(self.subtitle_label)

        layout.addStretch()

        self.min_button = QPushButton("─")
        self.min_button.setObjectName("titleBtn")
        self.min_button.setCursor(Qt.PointingHandCursor)
        self.min_button.clicked.connect(self.minimize_clicked)
        layout.addWidget(self.min_button)

        max_button = QPushButton("□")
        max_button.setObjectName("titleBtnMax")
        max_button.setEnabled(False)
        layout.addWidget(max_button)

        self.close_button = QPushButton("✕")
        self.close_button.setObjectName("titleBtnClose")
        self.close_button.setCursor(Qt.PointingHandCursor)
        self.close_button.clicked.connect(self.close_clicked)
        layout.addWidget(self.close_button)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            window = self.window().windowHandle()
            if window is not None:
                window.startSystemMove()
        super().mousePressEvent(event)
