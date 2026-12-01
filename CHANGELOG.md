# Changelog

## 0.0.5 — Wireless repair and performance

With USB connected, Phonelink reads the phone's own Wireless debugging record
(`dumpsys adb`) and Wi-Fi address, replaces a stale saved port, and reconnects
automatically. It turns on a disabled setting, or restarts one that offers no port,
once over USB, and otherwise explains the phone-side step. New `wirelessDebug`,
`wirelessAction` and `wirelessDebugDetail` status fields, panel guidance, **Enable
Wi-Fi Debugging** and **Open on Phone** actions, and `enable-wireless` /
`wireless-settings` commands. `restore-wireless` now reports its outcome. Blind
off/on toggling is kept only for phones without a readable adb_wifi record.

Phone history writes only on meaningful changes or after ten minutes to refresh
last-seen times. The bar polls D-Bus, caches the service version, and reports
busy replies before marking the service unavailable (#12).

Low-resource video is opt-in and caps scrcpy at 1280 pixels, 4 Mbps, and
30 fps. The systemd watchdog restarts a stalled tray after active scrcpy
mirroring ends (#14).

## 0.0.4 — Right-click menu and up-to-date service state

Right-click opens a titled Phonelink menu with status, installed service version, Open,
Refresh and a service entry that reads Install, Update, Start or Up to date · Reinstall
from live status. The setup panel states when the service is current and offers
Reinstall anyway as a secondary repair action; buttons no longer flicker during polls.

## 0.0.3 — Guided service installation

Add confirmed per-user installation from bundled source, native setup controls,
preflight checks, login-start choice, progress, cancellation/retry and copyable agent
instructions. Stage builds before stopping the service, serialize jobs, preserve phone
data and restore prior installation files/service state on normal failure or cancel.
Block replacement of system/custom installations and retain interrupted-job backups.


## 0.0.2 — Native plugin integration

Add the native Omarchy manifest, phone bar widget, bounded service bridge, translated
status messages and explicit backend prerequisites. The existing service remains
responsible for connections. A renewable runtime lease suppresses the duplicate
tray icon and restores standalone access after plugin removal. Guided service
installation is tracked separately in issue 5. Add bridge, lease and plugin checks.

## Unreleased

Fix #2: render a recognizable phone icon directly through the system-tray protocol,
including offline, connected and mirroring states. Per-user launcher icons resolve
to the installed SVG path. Document pinning the tray next to network indicators.

## v0.0.1 — 2026-11-11

Documentation release. Clarifies Omarchy / Android / scrcpy discovery and the distinction
between tested Omarchy support and expected, untested compatibility on other Hyprland
desktops. Adds first-phone setup, USB and wireless debugging, launcher integration,
login-service checks, installation methods, update steps and agent guidance.
Application and package version metadata is aligned to 0.0.1; runtime behavior is unchanged.

## v0.0.0 — 2026-11-11

Initial tagged source release: tray service, compact status panel, scrcpy control and
recovery, phone/endpoint history, user and Arch package installers, and launcher integration.
Earlier 0.1.x development-build numbers predate official Git release numbering.
