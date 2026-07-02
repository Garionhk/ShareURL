"""In-window settings view (replaces the old modal dialog, per the redesign)."""

import threading

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from . import ntfy
from .config import Settings
from .strings import tr
from .widgets import ToggleSwitch


class _TestResultBridge(QObject):
    finished = Signal(bool, str)  # ok, error text


class ToggleRow(QFrame):
    """Full-width clickable row: label left, ToggleSwitch right."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("toggleRow")
        self.setCursor(Qt.PointingHandCursor)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(2, 14, 2, 14)
        self.label = QLabel("")
        self.label.setObjectName("toggleLabel")
        layout.addWidget(self.label)
        layout.addStretch()
        self.switch = ToggleSwitch()
        layout.addWidget(self.switch)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            self.switch.toggle()
        super().mousePressEvent(event)


class SettingsPage(QWidget):
    back_requested = Signal()
    save_requested = Signal()
    toast_requested = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 20)
        layout.setSpacing(16)

        # Header: back button + title
        header = QHBoxLayout()
        header.setSpacing(12)
        self.back_button = QPushButton("‹")
        self.back_button.setObjectName("backBtn")
        self.back_button.setCursor(Qt.PointingHandCursor)
        self.back_button.clicked.connect(self.back_requested)
        header.addWidget(self.back_button)
        self.title_label = QLabel(tr("settings_title"))
        self.title_label.setObjectName("pageTitle")
        header.addWidget(self.title_label)
        header.addStretch()
        layout.addLayout(header)

        # Port
        self.port_label = QLabel(tr("lbl_port"))
        self.port_label.setObjectName("formLabel")
        layout.addWidget(self.port_label)
        self.port_edit = QLineEdit()
        self.port_edit.setObjectName("settingsInput")
        self.port_edit.setFixedWidth(120)
        self.port_edit.setValidator(QIntValidator(1, 65535, self))
        self.port_edit.setToolTip(tr("hint_port"))
        layout.addWidget(self.port_edit)

        # ntfy
        self.ntfy_label = QLabel(tr("lbl_ntfy"))
        self.ntfy_label.setObjectName("formLabel")
        layout.addWidget(self.ntfy_label)
        ntfy_row = QHBoxLayout()
        ntfy_row.setSpacing(10)
        self.ntfy_edit = QLineEdit()
        self.ntfy_edit.setObjectName("settingsInput")
        self.ntfy_edit.setPlaceholderText(tr("ntfy_placeholder"))
        ntfy_row.addWidget(self.ntfy_edit, 1)
        self.test_button = QPushButton(tr("btn_ntfy_test"))
        self.test_button.setObjectName("ntfyTestBtn")
        self.test_button.setCursor(Qt.PointingHandCursor)
        self.test_button.setFixedHeight(40)
        self.test_button.clicked.connect(self._send_test)
        ntfy_row.addWidget(self.test_button)
        layout.addLayout(ntfy_row)
        self.ntfy_hint = QLabel(tr("hint_ntfy"))
        self.ntfy_hint.setObjectName("formHint")
        layout.addWidget(self.ntfy_hint)

        # Toggles
        toggles_box = QVBoxLayout()
        toggles_box.setSpacing(0)
        self.auto_share_row = ToggleRow()
        self.start_min_row = ToggleRow()
        self.autorun_row = ToggleRow()
        for row in (self.auto_share_row, self.start_min_row, self.autorun_row):
            toggles_box.addWidget(row)
        layout.addLayout(toggles_box)

        # Save
        self.save_button = QPushButton(tr("btn_save"))
        self.save_button.setObjectName("saveBtn")
        self.save_button.setCursor(Qt.PointingHandCursor)
        self.save_button.setFixedHeight(48)
        self.save_button.clicked.connect(self._on_save)
        layout.addWidget(self.save_button)

        layout.addStretch()

        self._test_bridge = _TestResultBridge()
        self._test_bridge.finished.connect(self._on_test_finished)
        self.retranslate()

    # ---- data binding ---------------------------------------------------

    def load_from(self, settings: Settings) -> None:
        self.port_edit.setText(str(settings.service_port))
        self.ntfy_edit.setText(settings.ntfy_topic)
        self.auto_share_row.switch.setChecked(settings.auto_start_sharing)
        self.start_min_row.switch.setChecked(settings.start_minimized)
        self.autorun_row.switch.setChecked(settings.launch_on_startup)

    def apply_to(self, settings: Settings) -> None:
        settings.service_port = int(self.port_edit.text())
        settings.ntfy_topic = self.ntfy_edit.text().strip()
        settings.auto_start_sharing = self.auto_share_row.switch.isChecked()
        settings.start_minimized = self.start_min_row.switch.isChecked()
        settings.launch_on_startup = self.autorun_row.switch.isChecked()

    def validate(self) -> str | None:
        """Return an error message, or None if inputs are valid."""
        text = self.port_edit.text()
        if not text.isdigit() or not (1 <= int(text) <= 65535):
            return tr("err_port_invalid")
        if not self._ntfy_url_valid(self.ntfy_edit.text().strip()):
            return tr("err_ntfy_url")
        return None

    @staticmethod
    def _ntfy_url_valid(url: str) -> bool:
        return not url or url.startswith(("http://", "https://"))

    def _on_save(self) -> None:
        error = self.validate()
        if error:
            self.toast_requested.emit(error)
            return
        self.save_requested.emit()

    def retranslate(self) -> None:
        self.title_label.setText(tr("settings_title"))
        self.port_label.setText(tr("lbl_port"))
        self.port_edit.setToolTip(tr("hint_port"))
        self.ntfy_label.setText(tr("lbl_ntfy"))
        self.ntfy_edit.setPlaceholderText(tr("ntfy_placeholder"))
        self.ntfy_hint.setText(tr("hint_ntfy"))
        self.test_button.setText(tr("btn_ntfy_test"))
        self.auto_share_row.label.setText(tr("chk_auto_start"))
        self.start_min_row.label.setText(tr("chk_start_minimized"))
        self.autorun_row.label.setText(tr("chk_run_on_boot"))
        self.save_button.setText(tr("btn_save"))

    # ---- ntfy test ---------------------------------------------------------

    def _send_test(self) -> None:
        topic = self.ntfy_edit.text().strip()
        if not topic:
            self.toast_requested.emit(tr("err_ntfy_empty"))
            return
        if not self._ntfy_url_valid(topic):
            self.toast_requested.emit(tr("err_ntfy_url"))
            return

        self.test_button.setEnabled(False)

        def worker():
            try:
                ntfy.send_test_notification(topic)
                self._test_bridge.finished.emit(True, "")
            except Exception as exc:
                self._test_bridge.finished.emit(False, str(exc))

        threading.Thread(target=worker, daemon=True).start()

    def _on_test_finished(self, ok: bool, error: str) -> None:
        self.test_button.setEnabled(True)
        if ok:
            self.toast_requested.emit(tr("ntfy_test_ok"))
        else:
            self.toast_requested.emit(tr("ntfy_test_fail", error=error))
