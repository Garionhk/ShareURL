"""Build the ShareURL icon pack from the master artwork.

Source of truth: assets/icon-source.png (1024x1024 RGBA).
Outputs:
  - assets/icon.ico   multi-resolution Windows icon (exe + tray + window)
  - assets/icon.png   256px master used at runtime and in the README

Run after changing the artwork:  python tools/make_icon.py
"""

from pathlib import Path

from PIL import Image

ASSETS = Path(__file__).resolve().parent.parent / "assets"
SOURCE = ASSETS / "icon-source.png"
ICO_OUT = ASSETS / "icon.ico"
PNG_OUT = ASSETS / "icon.png"

# Windows ICO caps at 256px; include the small sizes Explorer/tray actually use.
ICO_SIZES = [16, 24, 32, 48, 64, 128, 256]
PNG_MASTER = 256


def load_source() -> Image.Image:
    if not SOURCE.is_file():
        raise SystemExit(f"Missing source artwork: {SOURCE}")
    img = Image.open(SOURCE).convert("RGBA")
    if img.width != img.height:  # pad to square so nothing is stretched
        side = max(img.size)
        square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        square.alpha_composite(img, ((side - img.width) // 2, (side - img.height) // 2))
        img = square
    return img


def main() -> None:
    src = load_source()

    # High-quality LANCZOS downscale for each embedded size.
    frames = [src.resize((s, s), Image.LANCZOS) for s in ICO_SIZES]
    frames[-1].save(
        ICO_OUT,
        format="ICO",
        sizes=[(s, s) for s in ICO_SIZES],
        append_images=frames[:-1],
    )
    print(f"Wrote {ICO_OUT}  ({', '.join(f'{s}px' for s in ICO_SIZES)})")

    src.resize((PNG_MASTER, PNG_MASTER), Image.LANCZOS).save(PNG_OUT, format="PNG")
    print(f"Wrote {PNG_OUT}  ({PNG_MASTER}px)")


if __name__ == "__main__":
    main()
