"""Design tokens and the application stylesheet.

Palette and metrics come from the "ShareURL Redesign" Claude Design file:
dark near-black surfaces with a Cloudflare-orange accent.
"""

# ---- palette ----------------------------------------------------------
ACCENT = "#FF6A00"
ACCENT_HOVER = "#FF7A1A"
ACCENT_SOFT = "rgba(255,106,0,0.14)"
ACCENT_SOFT_HOVER = "rgba(255,138,60,0.22)"
ACCENT_BORDER = "rgba(255,106,0,0.45)"

BG_WINDOW = "#0C0D0F"
BG_TITLEBAR = "#111214"
BG_PILL = "#141518"
BG_INPUT = "#121316"
BG_LOG = "#0A0B0D"
BG_QR_EMPTY = "#0F1012"
BG_HOVER = "#1B1C20"
BG_CTA_IDLE = "#17181B"
BG_CTA_WAIT = "#1A1B1F"

BORDER_WINDOW = "#26272C"
BORDER_SUBTLE = "#1D1E22"
BORDER_PILL = "#222327"
BORDER_INPUT = "#232429"
BORDER_HOVER = "#33343A"
BORDER_CTA_STOP = "#33343B"
BORDER_QR_DASH = "#2B2C31"
BORDER_ROW = "#1B1C20"

TEXT_MAIN = "#F5F5F4"
TEXT_SOFT = "#D6D7DC"
TEXT_MUTED = "#A6A7AE"
TEXT_LABEL = "#8B8C93"
TEXT_DIM = "#6E6F77"
TEXT_FAINT = "#5A5B63"
TEXT_QUIET = "#54555C"
TEXT_GHOST = "#3A3B42"
TEXT_CTA_ON_ACCENT = "#131316"

DOT_STOPPED = "#55565E"
DOT_WAIT = "#FFCC66"
DOT_OK = "#4ADE80"
DOT_ERR = "#FF5252"

LOG_TIME = "#54555C"
LOG_INFO = "#9A9BA3"
LOG_OK = ACCENT
LOG_WARN = "#FFCC66"

QR_MODULE = "#111214"  # QR foreground color in the design (legacy)
QR_BG = "#000000"           # QR card / code background
QR_MODULE_FG = "#FF7A1A"    # bright-orange QR modules

TOGGLE_OFF = "#2A2B31"
KNOB = "#F5F5F4"

FONT_UI = '"Space Grotesk","Noto Sans TC","Microsoft JhengHei UI","Segoe UI"'
FONT_MONO = '"JetBrains Mono","Cascadia Mono","Consolas"'

RADIUS_WINDOW = 14


def build_qss() -> str:
    return f"""
    #windowFrame {{
        background: {BG_WINDOW};
        border: 1px solid {BORDER_WINDOW};
        border-radius: {RADIUS_WINDOW}px;
    }}
    #windowFrame QWidget {{
        font-family: {FONT_UI};
        color: {TEXT_MAIN};
        background: transparent;
    }}

    /* ---- title bar ------------------------------------------------ */
    #titleBar {{
        background: {BG_TITLEBAR};
        border-bottom: 1px solid {BORDER_SUBTLE};
        border-top-left-radius: {RADIUS_WINDOW}px;
        border-top-right-radius: {RADIUS_WINDOW}px;
    }}
    #titleText {{ font-size: 14px; font-weight: 700; background: transparent; }}
    #subtitleText {{ font-size: 12px; color: {TEXT_DIM}; background: transparent; }}
    QPushButton#titleBtn, QPushButton#titleBtnClose, QPushButton#titleBtnMax {{
        background: transparent; border: none; border-radius: 7px;
        color: #9A9BA3; font-size: 12px; min-width: 36px; max-width: 36px;
        min-height: 32px; max-height: 32px;
    }}
    QPushButton#titleBtn:hover {{ background: {BG_HOVER}; color: {TEXT_MAIN}; }}
    QPushButton#titleBtnClose:hover {{ background: #3B1414; color: #FF6B6B; }}
    QPushButton#titleBtnMax {{ color: #4A4B52; }}

    /* ---- status pills ---------------------------------------------- */
    QFrame#pill {{
        background: {BG_PILL};
        border: 1px solid {BORDER_PILL};
        border-radius: 13px;
    }}
    QLabel#pillText {{ font-size: 12px; color: {TEXT_MUTED}; background: transparent; }}

    /* ---- warning banner --------------------------------------------- */
    QLabel#warnBanner {{
        background: rgba(255,204,102,0.08);
        border: 1px solid rgba(255,204,102,0.35);
        color: {LOG_WARN};
        border-radius: 10px;
        padding: 8px 12px;
        font-size: 12px;
    }}

    /* ---- QR area ------------------------------------------------------ */
    QFrame#qrCard {{
        background: {QR_BG};
        border: 1px solid {ACCENT_BORDER};
        border-radius: 16px;
    }}
    QFrame#qrPlaceholder {{
        background: {BG_QR_EMPTY};
        border: 2px dashed {BORDER_QR_DASH};
        border-radius: 16px;
    }}
    QLabel#qrHintStopped {{ font-size: 13px; color: {TEXT_FAINT}; background: transparent; }}
    QLabel#qrHintWait {{ font-size: 13px; color: {TEXT_LABEL}; background: transparent; }}

    /* ---- URL row --------------------------------------------------------- */
    QLineEdit#urlBox {{
        background: {BG_INPUT};
        border: 1px solid {BORDER_INPUT};
        border-radius: 10px;
        padding: 12px 14px;
        font-family: {FONT_MONO};
        font-size: 12px;
        color: {TEXT_MAIN};
    }}
    QLineEdit#urlBox[empty="true"] {{ color: {TEXT_FAINT}; }}
    QPushButton#copyBtn {{
        background: {ACCENT_SOFT};
        color: {ACCENT};
        border: 1px solid {ACCENT_BORDER};
        border-radius: 10px;
        padding: 0 18px;
        font-weight: 600;
        font-size: 13px;
    }}
    QPushButton#copyBtn:hover {{ background: {ACCENT_SOFT_HOVER}; }}
    QPushButton#copyBtn:disabled {{
        background: {BG_INPUT}; color: {TEXT_FAINT}; border-color: {BORDER_INPUT};
    }}

    /* ---- CTA ---------------------------------------------------------------- */
    QPushButton#cta {{ border-radius: 12px; }}
    QPushButton#cta[phase="start"] {{
        background: {ACCENT}; color: {TEXT_CTA_ON_ACCENT}; border: none;
        font-size: 17px; font-weight: 700;
    }}
    QPushButton#cta[phase="start"]:hover {{ background: {ACCENT_HOVER}; }}
    QPushButton#cta[phase="connecting"] {{
        background: {BG_CTA_WAIT}; color: {TEXT_LABEL};
        border: 1px solid {BORDER_WINDOW};
        font-size: 16px; font-weight: 600;
    }}
    QPushButton#cta[phase="stop"] {{
        background: {BG_CTA_IDLE}; color: #F4F4F5;
        border: 1px solid {BORDER_CTA_STOP};
        font-size: 16px; font-weight: 600;
    }}
    QPushButton#cta[phase="stop"]:hover {{ border-color: #FF5A5A; color: #FF8080; }}

    /* ---- footer buttons -------------------------------------------------------- */
    QPushButton#footerBtn {{
        background: {BG_PILL};
        border: 1px solid {BORDER_PILL};
        color: {TEXT_MUTED};
        font-size: 12px; font-weight: 600;
        padding: 7px 12px;
        border-radius: 8px;
    }}
    QPushButton#footerBtn:hover {{ border-color: {BORDER_HOVER}; color: {TEXT_MAIN}; }}
    QPushButton#footerBtnAccent {{
        background: {BG_PILL};
        border: 1px solid {BORDER_PILL};
        color: {TEXT_MUTED};
        font-size: 12px; font-weight: 600;
        padding: 7px 12px;
        border-radius: 8px;
    }}
    QPushButton#footerBtnAccent:hover {{ border-color: {ACCENT_BORDER}; color: {ACCENT}; }}

    /* ---- log section ------------------------------------------------------------- */
    QFrame#logSection {{
        background: {BG_LOG};
        border-top: 1px solid {BORDER_SUBTLE};
        border-bottom-left-radius: {RADIUS_WINDOW}px;
        border-bottom-right-radius: {RADIUS_WINDOW}px;
    }}
    QLabel#logHeader {{
        font-size: 11px; font-weight: 700; color: {TEXT_DIM}; background: transparent;
    }}
    QLabel#logCount {{
        font-size: 10px; color: {ACCENT}; background: {ACCENT_SOFT};
        border-radius: 8px; padding: 1px 8px;
        font-family: {FONT_MONO};
    }}
    QPushButton#clearBtn {{
        background: none; border: none; color: {TEXT_QUIET}; font-size: 11px;
    }}
    QPushButton#clearBtn:hover {{ color: {TEXT_MUTED}; }}
    QTextEdit#logView {{
        background: transparent; border: none;
        font-family: {FONT_MONO}; font-size: 11px;
        color: {LOG_INFO};
    }}

    /* ---- settings page --------------------------------------------------------------- */
    QPushButton#backBtn {{
        background: {BG_PILL}; border: 1px solid {BORDER_PILL};
        border-radius: 9px; color: {TEXT_MUTED};
        min-width: 34px; max-width: 34px; min-height: 34px; max-height: 34px;
        font-size: 14px;
    }}
    QPushButton#backBtn:hover {{ border-color: {BORDER_HOVER}; color: {TEXT_MAIN}; }}
    QLabel#pageTitle {{ font-size: 16px; font-weight: 700; background: transparent; }}
    QLabel#formLabel {{ font-size: 12px; font-weight: 600; color: {TEXT_LABEL}; background: transparent; }}
    QLabel#formHint {{ font-size: 11px; color: {TEXT_FAINT}; background: transparent; }}
    QLineEdit#settingsInput {{
        background: {BG_INPUT};
        border: 1px solid {BORDER_INPUT};
        border-radius: 10px;
        padding: 11px 14px;
        font-family: {FONT_MONO};
        font-size: 12px;
        color: {TEXT_MAIN};
    }}
    QLineEdit#settingsInput:focus {{ border-color: {ACCENT_BORDER}; }}
    QFrame#toggleRow {{ border-bottom: 1px solid {BORDER_ROW}; }}
    QLabel#toggleLabel {{ font-size: 13px; color: {TEXT_SOFT}; background: transparent; }}
    QPushButton#saveBtn {{
        background: {ACCENT}; color: {TEXT_CTA_ON_ACCENT}; border: none;
        border-radius: 12px; font-size: 15px; font-weight: 700;
    }}
    QPushButton#saveBtn:hover {{ background: {ACCENT_HOVER}; }}
    QPushButton#ntfyTestBtn {{
        background: {ACCENT_SOFT}; color: {ACCENT};
        border: 1px solid {ACCENT_BORDER}; border-radius: 10px;
        padding: 0 14px; font-weight: 600; font-size: 12px;
    }}
    QPushButton#ntfyTestBtn:hover {{ background: {ACCENT_SOFT_HOVER}; }}
    QPushButton#ntfyTestBtn:disabled {{
        background: {BG_INPUT}; color: {TEXT_FAINT}; border-color: {BORDER_INPUT};
    }}

    /* ---- toast ------------------------------------------------------------------------- */
    QLabel#toast {{
        background: {BG_HOVER};
        border: 1px solid #2C2D33;
        color: {TEXT_MAIN};
        padding: 10px 18px;
        border-radius: 10px;
        font-size: 13px;
    }}

    /* ---- scrollbars ---------------------------------------------------------------------- */
    QScrollBar:vertical {{
        background: transparent; width: 8px; margin: 0;
    }}
    QScrollBar::handle:vertical {{
        background: {TOGGLE_OFF}; border-radius: 4px; min-height: 24px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}

    /* ---- message boxes (restart prompt, errors) --------------------------------------------- */
    QMessageBox {{ background-color: {BG_CTA_IDLE}; }}
    QMessageBox QLabel {{ color: {TEXT_MAIN}; font-family: {FONT_UI}; font-size: 13px; }}
    QMessageBox QPushButton {{
        background: {BG_PILL}; border: 1px solid {BORDER_PILL};
        color: {TEXT_MAIN}; border-radius: 8px;
        padding: 7px 16px; font-size: 12px; font-weight: 600;
    }}
    QMessageBox QPushButton:hover {{ border-color: {ACCENT_BORDER}; color: {ACCENT}; }}
    """
