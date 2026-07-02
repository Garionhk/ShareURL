"""Main window (frameless dark card), system tray, and UI↔tunnel glue.

Visual design follows the "ShareURL Redesign" Claude Design file: near-black
surfaces, orange accent, custom title bar, status pills, in-window settings
page, and toast notifications.
"""

import html
import logging
import time

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction, QColor, QIcon, QTextCursor
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QLayout,
    QLineEdit,
    QMenu,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QSystemTrayIcon,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from . import ntfy, strings, theme
from .config import Settings
from .logsetup import SUCCESS, LogBridge, QtLogHandler
from .qrmake import make_qr_pixmap
from .settings_page import SettingsPage
from .strings import tr
from .tunnel import TunnelManager, TunnelState
from .util import find_asset, find_cloudflared, probe_local_service, set_launch_on_startup
from .widgets import QRGlyph, Spinner, StatusPill, TitleBar, logo_pixmap

log = logging.getLogger("shareurl.ui")

SERVICE_CHECK_INTERVAL_MS = 15_000
QR_CARD_SIZE = 268
QR_IMAGE_SIZE = 236
WINDOW_WIDTH = 500
TOAST_MS = 1900


def make_app_icon() -> QIcon:
    """Window/tray icon: prefer the multi-size .ico, fall back to the logo."""
    ico = find_asset("icon.ico")
    if ico is not None:
        icon = QIcon(str(ico))
        if not icon.isNull():
            return icon
    return QIcon(logo_pixmap(64))


class MainWindow(QWidget):
    def __init__(self, settings: Settings):
        super().__init__()
        self.settings = settings
        self.current_url: str | None = None
        self.online_since: float | None = None
        self.service_up: bool | None = None  # None = not probed yet
        self._log_count = 0
        self._tray_hint_shown = False
        self._quitting = False

        self.tunnel = TunnelManager(find_cloudflared, lambda: self.settings.service_port)
        self.tunnel.url_ready.connect(self._on_url_ready)
        self.tunnel.state_changed.connect(self._on_tunnel_state)

        self._icon = make_app_icon()
        self.setWindowIcon(self._icon)
        self.setWindowTitle(tr("app_title"))
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        QApplication.instance().setStyleSheet(theme.build_qss())

        self._build_ui()
        self._build_tray()
        self._attach_log_panel()
        self._retranslate()

        # Local service probe: immediately, then every 15 s.
        self.service_timer = QTimer(self)
        self.service_timer.timeout.connect(self._check_service)
        self.service_timer.start(SERVICE_CHECK_INTERVAL_MS)
        self._check_service()

        # Uptime label refresh.
        self.uptime_timer = QTimer(self)
        self.uptime_timer.timeout.connect(self._refresh_tunnel_pill)
        self.uptime_timer.start(1000)

        QApplication.instance().aboutToQuit.connect(self._on_about_to_quit)

        if self.settings.auto_start_sharing:
            QTimer.singleShot(300, self.start_sharing)

    # ---- UI construction -------------------------------------------------

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSizeConstraint(QLayout.SetFixedSize)

        self.container = QFrame()
        self.container.setObjectName("windowFrame")
        self.container.setFixedWidth(WINDOW_WIDTH)
        outer.addWidget(self.container)

        root = QVBoxLayout(self.container)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.title_bar = TitleBar()
        self.title_bar.subtitle_label.setText(tr("subtitle"))
        self.title_bar.minimize_clicked.connect(self.showMinimized)
        self.title_bar.close_clicked.connect(self.close)
        root.addWidget(self.title_bar)

        self.stack = QStackedWidget()
        root.addWidget(self.stack)

        self.main_page = self._build_main_page()
        self.stack.addWidget(self.main_page)

        self.settings_page = SettingsPage()
        self.settings_page.back_requested.connect(self._close_settings)
        self.settings_page.save_requested.connect(self._save_settings)
        self.settings_page.toast_requested.connect(self.show_toast)
        self.stack.addWidget(self.settings_page)

        # Toast overlay
        self._toast = QLabel("", self.container)
        self._toast.setObjectName("toast")
        self._toast.hide()
        self._toast_timer = QTimer(self)
        self._toast_timer.setSingleShot(True)
        self._toast_timer.timeout.connect(self._toast.hide)

    def _build_main_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # --- status pills ---
        pills_row = QHBoxLayout()
        pills_row.setContentsMargins(20, 16, 20, 0)
        self.tunnel_pill = StatusPill()
        pills_row.addWidget(self.tunnel_pill)
        pills_row.addStretch()
        self.service_pill = StatusPill()
        pills_row.addWidget(self.service_pill)
        layout.addLayout(pills_row)

        # --- warning banner (service down while sharing) ---
        banner_row = QHBoxLayout()
        banner_row.setContentsMargins(20, 12, 20, 0)
        self.warning_label = QLabel("")
        self.warning_label.setObjectName("warnBanner")
        self.warning_label.setWordWrap(True)
        self.warning_label.hide()
        banner_row.addWidget(self.warning_label)
        layout.addLayout(banner_row)

        # --- QR area ---
        qr_row = QHBoxLayout()
        qr_row.setContentsMargins(20, 20, 20, 0)
        qr_row.addStretch()
        self.qr_stack = QStackedWidget()
        self.qr_stack.setFixedSize(QR_CARD_SIZE, QR_CARD_SIZE)

        # page 0: dashed placeholder (stopped / connecting states inside)
        placeholder = QFrame()
        placeholder.setObjectName("qrPlaceholder")
        ph_layout = QVBoxLayout(placeholder)
        ph_layout.setContentsMargins(0, 0, 0, 0)
        self.ph_stack = QStackedWidget()
        ph_layout.addWidget(self.ph_stack)

        stopped_w = QWidget()
        sw_layout = QVBoxLayout(stopped_w)
        sw_layout.setSpacing(14)
        sw_layout.addStretch()
        glyph = QRGlyph()
        sw_layout.addWidget(glyph, 0, Qt.AlignHCenter)
        self.qr_hint_stopped = QLabel(tr("qr_placeholder"))
        self.qr_hint_stopped.setObjectName("qrHintStopped")
        sw_layout.addWidget(self.qr_hint_stopped, 0, Qt.AlignHCenter)
        sw_layout.addStretch()
        self.ph_stack.addWidget(stopped_w)

        wait_w = QWidget()
        ww_layout = QVBoxLayout(wait_w)
        ww_layout.setSpacing(14)
        ww_layout.addStretch()
        ww_layout.addWidget(Spinner(28, 3), 0, Qt.AlignHCenter)
        self.qr_hint_wait = QLabel(tr("status_connecting"))
        self.qr_hint_wait.setObjectName("qrHintWait")
        ww_layout.addWidget(self.qr_hint_wait, 0, Qt.AlignHCenter)
        ww_layout.addStretch()
        self.ph_stack.addWidget(wait_w)

        self.qr_stack.addWidget(placeholder)

        # page 1: white QR card
        qr_card = QFrame()
        qr_card.setObjectName("qrCard")
        qc_layout = QVBoxLayout(qr_card)
        qc_layout.setContentsMargins(0, 0, 0, 0)
        self.qr_label = QLabel()
        self.qr_label.setFixedSize(QR_IMAGE_SIZE, QR_IMAGE_SIZE)
        self.qr_label.setAlignment(Qt.AlignCenter)
        self.qr_label.setStyleSheet(f"background: {theme.QR_BG}; border: none;")
        qc_layout.addWidget(self.qr_label, 0, Qt.AlignCenter)
        self.qr_stack.addWidget(qr_card)

        qr_row.addWidget(self.qr_stack)
        qr_row.addStretch()
        layout.addLayout(qr_row)

        # --- URL + copy ---
        url_row = QHBoxLayout()
        url_row.setContentsMargins(20, 18, 20, 0)
        url_row.setSpacing(10)
        self.url_edit = QLineEdit()
        self.url_edit.setObjectName("urlBox")
        self.url_edit.setReadOnly(True)
        self.url_edit.setPlaceholderText(tr("url_placeholder"))
        self.url_edit.setProperty("empty", "true")
        url_row.addWidget(self.url_edit, 1)
        self.copy_button = QPushButton(tr("btn_copy"))
        self.copy_button.setObjectName("copyBtn")
        self.copy_button.setCursor(Qt.PointingHandCursor)
        self.copy_button.setEnabled(False)
        self.copy_button.setFixedHeight(44)
        self.copy_button.clicked.connect(self.copy_url)
        url_row.addWidget(self.copy_button)
        layout.addLayout(url_row)

        # --- CTA ---
        cta_row = QHBoxLayout()
        cta_row.setContentsMargins(20, 16, 20, 4)
        self.toggle_button = QPushButton()
        self.toggle_button.setObjectName("cta")
        self.toggle_button.setCursor(Qt.PointingHandCursor)
        self.toggle_button.setFixedHeight(54)
        self.toggle_button.clicked.connect(self.toggle_sharing)
        self._cta_glow = QGraphicsDropShadowEffect(self.toggle_button)
        self._cta_glow.setBlurRadius(30)
        self._cta_glow.setOffset(0, 6)
        self._cta_glow.setColor(QColor(255, 106, 0, 90))
        self.toggle_button.setGraphicsEffect(self._cta_glow)
        cta_row.addWidget(self.toggle_button)
        layout.addLayout(cta_row)
        self._set_cta_phase("start")

        # --- footer: language + settings ---
        footer_row = QHBoxLayout()
        footer_row.setContentsMargins(20, 8, 20, 16)
        self.lang_button = QPushButton()
        self.lang_button.setObjectName("footerBtn")
        self.lang_button.setCursor(Qt.PointingHandCursor)
        self.lang_button.clicked.connect(self.toggle_language)
        footer_row.addWidget(self.lang_button)
        footer_row.addStretch()
        self.settings_button = QPushButton()
        self.settings_button.setObjectName("footerBtnAccent")
        self.settings_button.setCursor(Qt.PointingHandCursor)
        self.settings_button.clicked.connect(self.open_settings)
        footer_row.addWidget(self.settings_button)
        layout.addLayout(footer_row)

        # --- log section ---
        log_section = QFrame()
        log_section.setObjectName("logSection")
        ls_layout = QVBoxLayout(log_section)
        ls_layout.setContentsMargins(0, 0, 0, 0)
        ls_layout.setSpacing(0)

        log_header_row = QHBoxLayout()
        log_header_row.setContentsMargins(20, 10, 20, 4)
        log_header_row.setSpacing(8)
        self.log_header_label = QLabel(tr("log_header"))
        self.log_header_label.setObjectName("logHeader")
        font = self.log_header_label.font()
        font.setLetterSpacing(font.SpacingType.PercentageSpacing, 115)
        self.log_header_label.setFont(font)
        log_header_row.addWidget(self.log_header_label)
        self.log_count_label = QLabel("0")
        self.log_count_label.setObjectName("logCount")
        log_header_row.addWidget(self.log_count_label)
        log_header_row.addStretch()
        self.clear_button = QPushButton(tr("btn_clear"))
        self.clear_button.setObjectName("clearBtn")
        self.clear_button.setCursor(Qt.PointingHandCursor)
        self.clear_button.clicked.connect(self._clear_log)
        log_header_row.addWidget(self.clear_button)
        ls_layout.addLayout(log_header_row)

        self.log_view = QTextEdit()
        self.log_view.setObjectName("logView")
        self.log_view.setReadOnly(True)
        self.log_view.setFixedHeight(128)
        self.log_view.setPlaceholderText(tr("log_empty"))
        self.log_view.document().setMaximumBlockCount(500)
        self.log_view.setViewportMargins(12, 0, 4, 8)
        ls_layout.addWidget(self.log_view)

        layout.addWidget(log_section)
        return page

    # ---- log panel wiring ------------------------------------------------

    def _attach_log_panel(self) -> None:
        self._log_bridge = LogBridge()
        self._log_bridge.message.connect(self._append_log)
        logging.getLogger("shareurl").addHandler(QtLogHandler(self._log_bridge))

    def _append_log(self, time_str: str, message: str, levelno: int) -> None:
        if levelno >= logging.WARNING:
            color = theme.LOG_WARN
        elif levelno == SUCCESS:
            color = theme.LOG_OK
        else:
            color = theme.LOG_INFO
        self.log_view.append(
            f'<span style="color:{theme.LOG_TIME}">[{time_str}]</span> '
            f'<span style="color:{color}">{html.escape(message)}</span>'
        )
        self.log_view.moveCursor(QTextCursor.End)
        self._log_count += 1
        self.log_count_label.setText(str(self._log_count))

    def _clear_log(self) -> None:
        self.log_view.clear()
        self._log_count = 0
        self.log_count_label.setText("0")

    # ---- tray ----------------------------------------------------------------

    def _build_tray(self) -> None:
        self.tray = QSystemTrayIcon(self._icon, self)
        self.tray.setToolTip(tr("status_stopped"))

        menu = QMenu()
        self.tray_show_action = QAction(tr("tray_show"), self)
        self.tray_show_action.triggered.connect(self.show_window)
        menu.addAction(self.tray_show_action)

        self.tray_copy_action = QAction(tr("tray_copy_url"), self)
        self.tray_copy_action.setEnabled(False)
        self.tray_copy_action.triggered.connect(self.copy_url)
        menu.addAction(self.tray_copy_action)

        self.tray_toggle_action = QAction(tr("btn_start"), self)
        self.tray_toggle_action.triggered.connect(self.toggle_sharing)
        menu.addAction(self.tray_toggle_action)

        menu.addSeparator()
        self.tray_quit_action = QAction(tr("tray_quit"), self)
        self.tray_quit_action.triggered.connect(self.quit_app)
        menu.addAction(self.tray_quit_action)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.show()

    # ---- sharing control ---------------------------------------------------------

    def toggle_sharing(self) -> None:
        if self.tunnel.is_running():
            self.stop_sharing()
        else:
            self.start_sharing()

    def start_sharing(self) -> None:
        if self.tunnel.is_running():
            return
        if not find_cloudflared():
            QMessageBox.critical(self, tr("err_title"), tr("err_cloudflared_missing"))
            return
        self._check_service()
        self.tunnel.start()

    def stop_sharing(self) -> None:
        self.tunnel.stop()

    # ---- tunnel signal handlers ------------------------------------------------------

    def _on_url_ready(self, url: str) -> None:
        self.current_url = url
        self.url_edit.setText(url)
        self._set_url_empty(False)
        self.qr_label.setPixmap(make_qr_pixmap(url, QR_IMAGE_SIZE))
        self.qr_stack.setCurrentIndex(1)
        self.copy_button.setEnabled(True)
        self.copy_button.setText(tr("btn_copy"))
        self.tray_copy_action.setEnabled(True)
        self.tray.setToolTip(url)
        if self.settings.ntfy_topic:
            ntfy.send_url_notification(self.settings.ntfy_topic, url)

    def _on_tunnel_state(self, state: TunnelState) -> None:
        waiting = state in (TunnelState.STARTING, TunnelState.RECONNECTING)
        running = state not in (TunnelState.STOPPED, TunnelState.ERROR)

        if state == TunnelState.ONLINE:
            self.online_since = time.monotonic()
        else:
            self.online_since = None
            self.current_url = None
            self.copy_button.setEnabled(False)
            self.tray_copy_action.setEnabled(False)
            self.qr_stack.setCurrentIndex(0)
            self.ph_stack.setCurrentIndex(1 if waiting else 0)
            if waiting:
                self.url_edit.setText(tr("url_pending"))
            else:
                self.url_edit.clear()
            self._set_url_empty(True)

        if state == TunnelState.ONLINE:
            self._set_cta_phase("stop")
        elif waiting:
            self._set_cta_phase("connecting")
        else:
            self._set_cta_phase("start")

        self.tray_toggle_action.setText(tr("btn_stop") if running else tr("btn_start"))
        self._refresh_tunnel_pill()
        self._update_warning_banner()

    def _set_cta_phase(self, phase: str) -> None:
        self._cta_phase = phase
        if phase == "start":
            self.toggle_button.setText("▶  " + tr("btn_start"))
        elif phase == "connecting":
            self.toggle_button.setText(tr("status_connecting"))
        else:
            self.toggle_button.setText("■  " + tr("btn_stop"))
        self.toggle_button.setProperty("phase", phase)
        self._cta_glow.setEnabled(phase == "start")
        style = self.toggle_button.style()
        style.unpolish(self.toggle_button)
        style.polish(self.toggle_button)

    def _set_url_empty(self, empty: bool) -> None:
        self.url_edit.setProperty("empty", "true" if empty else "false")
        style = self.url_edit.style()
        style.unpolish(self.url_edit)
        style.polish(self.url_edit)

    def _refresh_tunnel_pill(self) -> None:
        state = self.tunnel.state
        if state == TunnelState.ONLINE and self.online_since is not None:
            uptime = int(time.monotonic() - self.online_since)
            hours, rest = divmod(uptime, 3600)
            minutes, seconds = divmod(rest, 60)
            text = f"{tr('status_sharing')} · {hours:02d}:{minutes:02d}:{seconds:02d}"
            self.tunnel_pill.set_state(text, theme.ACCENT, pulsing=True)
        elif state == TunnelState.STARTING:
            text = tr("status_connecting")
            self.tunnel_pill.set_state(text, theme.DOT_WAIT, pulsing=True)
        elif state == TunnelState.RECONNECTING:
            text = tr("status_reconnecting")
            self.tunnel_pill.set_state(text, theme.DOT_WAIT, pulsing=True)
        elif state == TunnelState.ERROR:
            text = tr("status_error")
            self.tunnel_pill.set_state(text, theme.DOT_ERR, pulsing=False)
        else:
            text = tr("status_stopped")
            self.tunnel_pill.set_state(text, theme.DOT_STOPPED, pulsing=False)
        self.tray.setToolTip(self.current_url or text)

    # ---- local service probe -------------------------------------------------------------

    def _check_service(self) -> None:
        was_up = self.service_up
        self.service_up = probe_local_service(self.settings.service_port)
        if self.service_up:
            self.service_pill.set_state(
                tr("service_up_pill", port=self.settings.service_port), theme.DOT_OK
            )
        else:
            self.service_pill.set_state(tr("service_down"), theme.DOT_ERR)
        if was_up is not self.service_up:  # log transitions (incl. first probe when up)
            if self.service_up:
                log.log(SUCCESS, tr("log_local_up", port=self.settings.service_port))
            elif was_up:  # only log "offline" on a real up→down transition
                log.warning(tr("log_local_down"))
        self._update_warning_banner()

    def _update_warning_banner(self) -> None:
        show = self.service_up is False and self.tunnel.state in (
            TunnelState.STARTING,
            TunnelState.ONLINE,
            TunnelState.RECONNECTING,
        )
        if show:
            self.warning_label.setText(tr("service_warning", port=self.settings.service_port))
        self.warning_label.setVisible(show)

    # ---- actions --------------------------------------------------------------------------------

    def copy_url(self) -> None:
        if not self.current_url:
            return
        QApplication.clipboard().setText(self.current_url)
        log.info(tr("log_copied"))
        self.show_toast(tr("toast_copied"))
        self.copy_button.setText(tr("btn_copied"))
        QTimer.singleShot(1600, lambda: self.copy_button.setText(tr("btn_copy")))

    def show_toast(self, message: str) -> None:
        self._toast.setText(message)
        self._toast.adjustSize()
        x = (self.container.width() - self._toast.width()) // 2
        y = self.container.height() - self._toast.height() - 24
        self._toast.move(x, y)
        self._toast.show()
        self._toast.raise_()
        self._toast_timer.start(TOAST_MS)

    # ---- settings page ------------------------------------------------------------------------------

    def open_settings(self) -> None:
        self.settings_page.load_from(self.settings)
        self.stack.setCurrentWidget(self.settings_page)

    def _close_settings(self) -> None:
        self.stack.setCurrentWidget(self.main_page)

    def _save_settings(self) -> None:
        old_port = self.settings.service_port
        self.settings_page.apply_to(self.settings)
        self.settings.save()
        log.log(SUCCESS, tr("log_settings_saved"))

        try:
            set_launch_on_startup(self.settings.launch_on_startup)
        except OSError as exc:
            log.warning(tr("log_autostart_failed", error=exc))

        self.stack.setCurrentWidget(self.main_page)
        self.show_toast(tr("toast_saved"))
        self._check_service()

        if self.settings.service_port != old_port and self.tunnel.is_running():
            box = QMessageBox(self)
            box.setWindowTitle(tr("port_changed_title"))
            box.setText(tr("port_changed_body"))
            restart_button = box.addButton(tr("btn_restart_now"), QMessageBox.AcceptRole)
            box.addButton(tr("btn_restart_later"), QMessageBox.RejectRole)
            box.exec()
            if box.clickedButton() is restart_button:
                self.tunnel.restart()

    # ---- language --------------------------------------------------------------------------------------

    def toggle_language(self) -> None:
        new_lang = "en" if strings.get_lang() == "zh" else "zh"
        strings.set_lang(new_lang)
        self.settings.language = new_lang
        self.settings.save()
        self._retranslate()

    def _retranslate(self) -> None:
        """Re-apply every visible text after a language switch."""
        self.setWindowTitle(tr("app_title"))
        self.title_bar.subtitle_label.setText(tr("subtitle"))
        self._set_cta_phase(self._cta_phase)
        self.copy_button.setText(tr("btn_copy"))
        self.lang_button.setText("🌐  " + tr("btn_lang_toggle"))
        self.settings_button.setText("⚙  " + tr("btn_settings"))
        self.url_edit.setPlaceholderText(tr("url_placeholder"))
        self.qr_hint_stopped.setText(tr("qr_placeholder"))
        self.qr_hint_wait.setText(tr("status_connecting"))
        self.log_header_label.setText(tr("log_header"))
        self.clear_button.setText(tr("btn_clear"))
        self.log_view.setPlaceholderText(tr("log_empty"))
        if not self.current_url:
            if self.tunnel.state in (TunnelState.STARTING, TunnelState.RECONNECTING):
                self.url_edit.setText(tr("url_pending"))
            else:
                self.url_edit.clear()
        running = self.tunnel.state not in (TunnelState.STOPPED, TunnelState.ERROR)
        self.tray_show_action.setText(tr("tray_show"))
        self.tray_copy_action.setText(tr("tray_copy_url"))
        self.tray_toggle_action.setText(tr("btn_stop") if running else tr("btn_start"))
        self.tray_quit_action.setText(tr("tray_quit"))
        self.settings_page.retranslate()
        self._check_service()  # refreshes service pill + warning banner
        self._refresh_tunnel_pill()

    # ---- window / tray plumbing ----------------------------------------------------------------------------

    def show_window(self) -> None:
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _on_tray_activated(self, reason) -> None:
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self.show_window()

    def quit_app(self) -> None:
        self._quitting = True
        QApplication.instance().quit()

    def closeEvent(self, event) -> None:
        # Window close (WM_CLOSE) minimizes to tray; real exit is tray → Quit.
        if not self._quitting and self.tray.isVisible():
            event.ignore()
            self.hide()
            if not self._tray_hint_shown:
                self._tray_hint_shown = True
                self.tray.showMessage(
                    tr("tray_minimized_title"),
                    tr("tray_minimized_body"),
                    QSystemTrayIcon.Information,
                    4000,
                )
        else:
            event.accept()
            self.quit_app()

    def _on_about_to_quit(self) -> None:
        self.tray.hide()
        self.tunnel.stop(join=True)
