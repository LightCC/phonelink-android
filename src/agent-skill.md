---
name: phonelink
description: Inspect and manage the local Phonelink tray service and USB or wireless scrcpy connections.
---

Run `phonelink status --json` for live connection state and saved phone profiles.
Use `phonelink start`, `phonelink stop`, or `phonelink retry` for screen control.
Check `wirelessDebug`, `wirelessAction` and `wirelessDebugDetail` in status before guessing why wireless fails;
with USB connected they come from the phone's own Wireless debugging record (setting, trusted network, port).
Use `phonelink enable-wireless` to turn on a disabled setting and `phonelink wireless-settings` to open Developer options on the phone.
Use `phonelink restore-wireless` only when the authorized phone is connected through USB.
It toggles modern Android wireless debugging; it does not enable legacy TCP port 5555.
Use `systemctl --user status phonelink.service` and `journalctl --user -u phonelink.service` for service diagnostics.
History is under `$XDG_STATE_HOME/omarchy/phonelink/history` (default `~/.local/state/omarchy/phonelink/history`).
`phones.json` retains verified phone identities and previous endpoints; daily JSONL files record events.
Do not replace or delete existing ADB keys. Do not pair a new phone without user authorization.
If pairing requires a secret, use the host assistant secure secret tool rather than asking for it in chat.
The bar bridge polls the session bus directly. A busy label means IPC missed its deadline.
After three missed polls, the widget reports unavailable. Start the service only
when the bus reports that it has no owner. An unchanged phone profile is saved
at most once per ten minutes to refresh its last-seen timestamps.

Enable **Low-resource video** in Settings before starting mirroring to cap scrcpy
at 1280 pixels, 4 Mbps, and 30 fps. It defaults off.
Use `systemctl --user show phonelink.service -p WatchdogUSec -p WatchdogTimestampMonotonic`
to check systemd watchdog configuration and heartbeats. Recovery is deferred while
the scrcpy child is alive so an existing mirroring session can continue.
