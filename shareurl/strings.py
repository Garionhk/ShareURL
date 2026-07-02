"""UI string table.

All user-visible text lives here. The app ships in Traditional Chinese
("zh"); an English ("en") column is kept in sync so translation later is a
one-line switch. Wording follows the "ShareURL Redesign" design file.
"""

import os

SUPPORTED_LANGS = ("zh", "en")

LANG = os.environ.get("SHAREURL_LANG", "zh")


def set_lang(lang: str) -> None:
    """Switch the UI language at runtime (callers must re-apply texts)."""
    global LANG
    LANG = lang if lang in SUPPORTED_LANGS else "zh"


def get_lang() -> str:
    return LANG


STRINGS = {
    # ---- window chrome -------------------------------------------------
    "app_title": {
        "zh": "ShareURL — 分享網址工具",
        "en": "ShareURL — URL sharing tool",
    },
    "subtitle": {"zh": "分享網址工具", "en": "Share URL Tool"},

    # ---- main view ------------------------------------------------------
    "btn_start": {"zh": "開始分享", "en": "Start Sharing"},
    "btn_stop": {"zh": "停止分享", "en": "Stop Sharing"},
    "btn_copy": {"zh": "複製", "en": "Copy"},
    "btn_copied": {"zh": "已複製", "en": "Copied"},
    "btn_settings": {"zh": "設定", "en": "Settings"},
    # Label shows the language you would switch TO.
    "btn_lang_toggle": {"zh": "English", "en": "中文"},
    "url_placeholder": {"zh": "尚未開始分享", "en": "Not sharing yet"},
    "url_pending": {"zh": "正在取得網址…", "en": "Getting URL…"},
    "qr_placeholder": {"zh": "QR Code 會顯示在這裡", "en": "QR Code will appear here"},

    # ---- tunnel status pill ----------------------------------------------
    "status_stopped": {"zh": "已停止", "en": "Stopped"},
    "status_sharing": {"zh": "分享中", "en": "Sharing"},
    "status_connecting": {"zh": "連線中…", "en": "Connecting…"},
    "status_reconnecting": {"zh": "重新連線中…", "en": "Reconnecting…"},
    "status_error": {"zh": "通道錯誤", "en": "Tunnel error"},

    # ---- local service pill -------------------------------------------------
    "service_up_pill": {
        "zh": "本機服務執行中 · 連接埠 {port}",
        "en": "Local service on port {port}",
    },
    "service_down": {"zh": "本機服務未執行", "en": "Local service not running"},
    "service_warning": {
        "zh": "找不到拍貼機服務（連接埠 {port}）。分享網址已建立，但訪客目前打不開網頁。請先啟動拍貼機服務。",
        "en": "Photobooth service not found on port {port}. The share URL exists but visitors cannot open the page. Please start the photobooth service first.",
    },

    # ---- log panel ---------------------------------------------------------------
    "log_header": {"zh": "記錄", "en": "LOG"},
    "btn_clear": {"zh": "清除", "en": "Clear"},
    "log_empty": {"zh": "尚無記錄", "en": "No events yet"},

    # ---- toasts ---------------------------------------------------------------------
    "toast_copied": {"zh": "已複製網址", "en": "URL copied"},
    "toast_saved": {"zh": "設定已儲存", "en": "Settings saved"},

    # ---- tray -----------------------------------------------------------------------------
    "tray_show": {"zh": "顯示視窗", "en": "Show Window"},
    "tray_copy_url": {"zh": "複製網址", "en": "Copy URL"},
    "tray_quit": {"zh": "結束", "en": "Quit"},
    "tray_minimized_title": {"zh": "ShareURL 仍在執行", "en": "ShareURL is still running"},
    "tray_minimized_body": {
        "zh": "程式已縮小到系統匣。點一下圖示可重新開啟視窗。",
        "en": "The app was minimized to the system tray. Click the icon to reopen.",
    },

    # ---- settings page --------------------------------------------------------------------
    "settings_title": {"zh": "設定", "en": "Settings"},
    "lbl_port": {"zh": "本機連接埠", "en": "Local port"},
    "hint_port": {
        "zh": "AI 拍貼機網頁服務在這台電腦使用的連接埠（預設 8080）。",
        "en": "The local port used by the AI photobooth web service (default 8080).",
    },
    "lbl_ntfy": {"zh": "ntfy 通知網址", "en": "ntfy notification URL"},
    "hint_ntfy": {
        "zh": "每次取得新網址時推播到手機（選用）",
        "en": "Push new URLs to your phone (optional)",
    },
    "ntfy_placeholder": {
        "zh": "https://ntfy.sh/my-secret-topic",
        "en": "https://ntfy.sh/my-secret-topic",
    },
    "btn_ntfy_test": {"zh": "測試", "en": "Test"},
    "chk_auto_start": {"zh": "程式啟動時自動分享", "en": "Auto-share on launch"},
    "chk_start_minimized": {"zh": "啟動時最小化", "en": "Start minimized"},
    "chk_run_on_boot": {"zh": "開機自動啟動", "en": "Run at startup"},
    "btn_save": {"zh": "儲存設定", "en": "Save Settings"},
    "err_port_invalid": {
        "zh": "連接埠必須是 1–65535 之間的數字",
        "en": "Port must be a number between 1 and 65535",
    },
    "err_ntfy_url": {
        "zh": "ntfy 網址必須以 http:// 或 https:// 開頭",
        "en": "The ntfy URL must start with http:// or https://",
    },
    "err_ntfy_empty": {
        "zh": "請先填寫 ntfy 通知網址",
        "en": "Enter an ntfy URL first",
    },
    "ntfy_test_ok": {
        "zh": "測試通知已送出！請檢查手機",
        "en": "Test notification sent! Check your phone",
    },
    "ntfy_test_fail": {
        "zh": "測試通知傳送失敗：{error}",
        "en": "Test notification failed: {error}",
    },

    # ---- port-changed prompt ------------------------------------------------------------------
    "port_changed_title": {"zh": "連接埠已變更", "en": "Port changed"},
    "port_changed_body": {
        "zh": "連接埠已變更，需要重新啟動分享才會生效。要立即重新啟動嗎？",
        "en": "The port was changed. Sharing must be restarted for it to take effect. Restart now?",
    },
    "btn_restart_now": {"zh": "立即重新啟動", "en": "Restart now"},
    "btn_restart_later": {"zh": "稍後", "en": "Later"},

    # ---- errors -----------------------------------------------------------------------------------
    "err_title": {"zh": "錯誤", "en": "Error"},
    "err_cloudflared_missing": {
        "zh": (
            "找不到 cloudflared.exe。\n\n"
            "請將 cloudflared.exe 放在本程式（ShareURL.exe）旁邊的資料夾中，"
            "然後再按一次「開始分享」。\n\n"
            "下載位置：\nhttps://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/"
        ),
        "en": (
            "cloudflared.exe was not found.\n\n"
            "Place cloudflared.exe in the same folder as ShareURL.exe, "
            "then click Start Sharing again.\n\n"
            "Download:\nhttps://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/"
        ),
    },

    # ---- ntfy notification content ---------------------------------------------------------------------
    "ntfy_url_title": {"zh": "ShareURL — 新網址", "en": "ShareURL — New URL"},
    "ntfy_test_title": {"zh": "ShareURL 測試通知", "en": "ShareURL test notification"},
    "ntfy_test_body": {
        "zh": "這是一則測試通知。看到這則訊息代表設定成功！",
        "en": "This is a test notification. If you can read this, setup works!",
    },

    # ---- log messages ---------------------------------------------------------------------------------------
    "log_tunnel_starting": {
        "zh": "正在啟動 cloudflared（本機連接埠 {port}）…",
        "en": "Starting cloudflared (local port {port})…",
    },
    "log_url_assigned": {"zh": "取得公開網址：{url}", "en": "Public URL ready: {url}"},
    "log_url_timeout": {
        "zh": "30 秒內未取得網址，正在重試（第 {n} 次失敗）…",
        "en": "No URL within 30 seconds, retrying (failure #{n})…",
    },
    "log_url_gave_up": {
        "zh": "連續 3 次無法取得網址，已停止。請檢查網路連線後再試。",
        "en": "Failed to get a URL 3 times in a row; giving up. Check your internet connection.",
    },
    "log_crashed": {
        "zh": "通道程序異常結束（代碼 {code}），{delay} 秒後自動重新啟動…",
        "en": "Tunnel process exited unexpectedly (code {code}); restarting in {delay}s…",
    },
    "log_stopped": {
        "zh": "已停止分享，舊網址已失效",
        "en": "Sharing stopped — old URL is now invalid",
    },
    "log_ntfy_sent": {"zh": "已推播新網址到 ntfy", "en": "Pushed new URL via ntfy"},
    "log_ntfy_failed": {
        "zh": "ntfy 通知傳送失敗：{error}",
        "en": "Failed to send ntfy notification: {error}",
    },
    "log_copied": {"zh": "網址已複製到剪貼簿", "en": "URL copied to clipboard"},
    "log_settings_saved": {"zh": "設定已儲存", "en": "Settings saved"},
    "log_autostart_failed": {
        "zh": "無法更新「開機自動啟動」設定：{error}",
        "en": "Could not update Windows startup entry: {error}",
    },
    "log_local_up": {
        "zh": "偵測到本機服務（連接埠 {port}）",
        "en": "Local service detected (port {port})",
    },
    "log_local_down": {"zh": "本機服務已離線", "en": "Local service offline"},
}


def tr(key: str, **kwargs) -> str:
    """Look up a UI string in the current language, with str.format args."""
    entry = STRINGS[key]
    text = entry.get(LANG) or entry["en"]
    return text.format(**kwargs) if kwargs else text
