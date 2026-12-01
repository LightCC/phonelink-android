# Phonelink status

| Date | Issue | State |
|---|---|---|
| 2026-12-01 | #10 | Wireless auto-repair merged through PR #11. |
| 2026-12-01 | #12 | Phone profile write throttling and direct D-Bus polling implemented. |
| 2026-12-01 | #14 | Opt-in video caps and the tray watchdog implemented. |

Source lives on Mirror. The ai-evoo desktop runs the per-user `phonelink.service`
and the Omarchy bar plugin. See the README for install and diagnostics. To roll
back, reinstall the previous revision and use the corresponding plugin revision.
Keep the user settings, history and ADB keys during updates and rollback.

On ai-evoo, twelve widget polls had a median wall time of 384 ms before and
67 ms after the D-Bus change. During steady Wi-Fi mirroring, `phones.json`
was replaced nine times before the change and zero times after, in two
45-second observation windows.
