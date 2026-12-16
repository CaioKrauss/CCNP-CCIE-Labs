# Configuration provenance

The two `*-rtc-reconstructed.cfg` files are incremental reconstructions from the source-chat proposal, corroborated by historical operational output and the later snapshots. They are not collected historical show runs.

`current-2026-12-08/` contains complete sanitized running-configs freshly read from XR1, XR2 and R2 at approximately 03:48 America/Sao_Paulo, plus R1 on the successful follow-up collection (2026-12-08T03:53:06.240272-03:00). They represent later shared-lab state, including LAB 36 configuration; do not use them as exact LAB 35 end-state backups. No routing changes or configuration saves were made during collection. Terminal pagination/width were adjusted for reading.

R1: the follow-up succeeded at privileged EXEC (R1#), recovering the complete running-config. Earlier reads were incomplete or failed to confirm the privileged prompt; the follow-up resolved collection without supplying a password. All four later running-configs are now available. Full historical LAB 35 configs for all four devices remain unavailable.

Passwords, secrets and encrypted authentication values are replaced with `<REDACTED>`. These sanitized backups are reference material and cannot restore authentication without locally supplied credentials.
