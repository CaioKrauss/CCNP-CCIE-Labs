# Configuration provenance

The two `*-rtc-reconstructed.cfg` files are incremental reconstructions from the source-chat proposal, corroborated by historical operational output and the later snapshots. They are not collected historical show runs.

`current-2026-12-08/` contains complete sanitized running-configs freshly read from XR1, XR2 and R2 at approximately 03:48 America/Sao_Paulo. They represent later shared-lab state, including LAB35 configuration; do not use them as exact LAB34 end-state backups. No routing changes or configuration saves were made during collection. Terminal pagination/width were adjusted for reading.

R1: first collection returned an incomplete configuration; retry reached user EXEC and privileged access was unavailable. No password was guessed or supplied. Full R1 show run remains pending. Full historical LAB34 configs for all four devices remain unavailable.

Passwords, secrets and encrypted authentication values are replaced with `<REDACTED>`. These sanitized backups are reference material and cannot restore authentication without locally supplied credentials.
