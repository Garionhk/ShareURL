"""QR code rendering (qrcode + Pillow → QPixmap)."""

import io

import qrcode
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

from . import theme

# Inverted scheme: bright-orange modules on a black background. Error
# correction is bumped to HIGH because inverted/colored codes are harder for
# some scanners, and the extra redundancy keeps them reliable.
QR_MODULE_COLOR = theme.QR_MODULE_FG
QR_BG_COLOR = theme.QR_BG


def make_qr_pixmap(url: str, size: int = 280) -> QPixmap:
    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)
    image = qr.make_image(fill_color=QR_MODULE_COLOR, back_color=QR_BG_COLOR)

    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    pixmap = QPixmap()
    pixmap.loadFromData(buffer.getvalue(), "PNG")
    # FastTransformation = nearest-neighbour, keeps QR module edges crisp
    return pixmap.scaled(size, size, Qt.KeepAspectRatio, Qt.FastTransformation)
