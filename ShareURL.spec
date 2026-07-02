# -*- mode: python ; coding: utf-8 -*-
# Build:  pyinstaller ShareURL.spec
# Produces a single-file windowed exe: dist/ShareURL.exe
#
# Put cloudflared.exe in this folder BEFORE building to bundle it inside
# the exe (recommended). If it is absent at build time, the app still
# works as long as cloudflared.exe sits next to ShareURL.exe at runtime.

import os

datas = []
if os.path.exists("cloudflared.exe"):
    datas.append(("cloudflared.exe", "."))
else:
    print("WARNING: cloudflared.exe not found — building without it. "
          "Place it next to ShareURL.exe before running the app.")

# Bundle the runtime logo so the title bar / tray / window icon show the
# artwork inside the frozen exe (icon.ico below is the embedded exe icon).
for asset in ("assets/icon.png", "assets/icon.ico"):
    if os.path.exists(asset):
        datas.append((asset, "assets"))

icon = "assets/icon.ico" if os.path.exists("assets/icon.ico") else None

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="ShareURL",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,   # --windowed
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon,
)
