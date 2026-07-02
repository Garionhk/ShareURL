# ShareURL

**English** · [繁體中文](README.zh-TW.md)

ShareURL is a small Windows app that shares a web service running on your PC —
such as your **AI photobooth** — as a public HTTPS link that anyone can open,
**with no account, no domain, and no router setup**.

It wraps Cloudflare's official `cloudflared` Quick Tunnel
(`trycloudflare.com`): Cloudflare terminates HTTPS at its edge, so visitors just
scan a QR code or open a `https://…trycloudflare.com` address from their phone.

![ShareURL main window](assets/screenshot-sharing.png)

## Quick start

1. Start the local service you want to share (the AI photobooth, default port
   **8080** — change it under **Settings** if yours differs).
2. Launch **ShareURL.exe** and click the big **Start Sharing** button.
3. After a few seconds you'll see:
   - the public URL (e.g. `https://amber-panda-delta.trycloudflare.com`), with a **Copy** button
   - a large QR code visitors can scan directly
4. Click **Stop Sharing** when you're done.

## ⚠️ The URL changes every time

- The share URL only works **while sharing is running**.
- **Every time you start sharing again you get a brand-new URL, and the old one
  dies permanently.** This is a property of free Cloudflare Quick Tunnels.
- If the connection drops, ShareURL automatically reconnects, gets a new URL,
  redraws the QR code, and — if ntfy is configured — pushes the new URL to your
  phone. It backs off between retries (2s → 4s → … → 60s) so it won't hammer
  your network while offline.

## Features

- **Live status** — the tunnel pill shows Stopped / Connecting / Sharing with
  uptime; a second pill shows whether your local service is actually reachable.
- **Local service warning** — if nothing is listening on the configured port,
  a banner reminds you that visitors can't load the page yet. It re-checks every
  15 seconds.
- **HTTP or HTTPS origins** — ShareURL detects whether your local service speaks
  plain HTTP or HTTPS (self-signed included) and points the tunnel at it
  correctly. Works for both the photobooth (HTTPS) and services like ComfyUI (HTTP).
- **ntfy phone notifications (optional)** — see below.
- **Language toggle** — switch the whole UI between English and 繁體中文 with
  the 🌐 button; your choice is remembered.
- **System tray** — closing the window minimizes to the tray. Click the tray
  icon to reopen; right-click it to copy the URL, start/stop sharing, or quit.
- **Event log** — the panel at the bottom (and a rotating `shareurl.log` file
  next to the exe) records every start, URL, reconnect, and error.

## ntfy phone notifications (optional)

Under **Settings**, enter your ntfy topic URL (e.g.
`https://ntfy.sh/my-secret-topic`). Each time a new URL is assigned, ShareURL
pushes it to your phone — tap the notification to open the link. Install the
[ntfy app](https://ntfy.sh/) and subscribe to the same topic first. Use the
**Test** button in Settings to confirm it works.

## Settings

Open **Settings** from the main window (no JSON to edit by hand):

- **Local port** — the port your service listens on (default 8080).
- **ntfy notification URL** — optional; must start with `http://` or `https://`.
- **Auto-share on launch** — start sharing automatically when the app opens.
- **Start minimized** — launch straight to the system tray.
- **Run at startup** — launch ShareURL when Windows starts.

Changing the port while sharing prompts you to restart the tunnel so the change
takes effect.

## cloudflared.exe

ShareURL needs Cloudflare's official `cloudflared.exe`, which is normally
**bundled inside ShareURL.exe**. If the app reports it can't find cloudflared,
download the **Windows (64-bit)** build from:

> https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/

Rename it to `cloudflared.exe` and place it in the same folder as
`ShareURL.exe`.

## What ShareURL does *not* do

- No accounts, logins, domains, or Cloudflare API keys.
- It does not run the web service being shared — it only creates the tunnel.

---

## Building from source (developers)

```bat
pip install -r requirements.txt pyinstaller
python tools\make_icon.py            :: generate assets\icon.ico (optional)
copy <downloaded cloudflared.exe> .  :: place in project root to bundle it
pyinstaller ShareURL.spec            :: produces dist\ShareURL.exe
```

Run in dev mode without building: `python main.py`

### Project layout

| Path | Purpose |
| --- | --- |
| `main.py` | Entry point |
| `shareurl/tunnel.py` | cloudflared subprocess, URL parsing, reconnect watchdog |
| `shareurl/main_window.py` | Frameless main window, tray, UI ↔ tunnel glue |
| `shareurl/settings_page.py` | In-window settings view |
| `shareurl/theme.py` | Dark/orange palette and Qt stylesheet |
| `shareurl/widgets.py` | Custom widgets (toggle, status dot, spinner, title bar) |
| `shareurl/strings.py` | zh / en string table |
| `shareurl/config.py` | Settings JSON persistence |
| `shareurl/ntfy.py` | ntfy push notifications |
| `shareurl/qrmake.py` | QR code rendering |
| `ShareURL.spec` | PyInstaller build config |
