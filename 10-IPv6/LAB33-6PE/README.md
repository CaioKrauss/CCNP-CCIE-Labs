# LAB 33 — 6PE IPv6 labeled-unicast over IPv4/SR-MPLS

**2026-12-07. Control and data plane validated.** Global table, no VRF. Topology R1 — XR1 — XR2 — R2. R1 Loopback33 `2001:DB8:3300:1::1/128`, R2 Loopback33 `2001:DB8:3300:2::2/128`. Reuse CE–PE IPv6 `2001:DB8:13::/64` and `2001:DB8:24::/64`.

XR1/XR2 BGP AS65000: `address-family ipv6 unicast` with `network` for local /128 and `allocate-label all`, neighbor loopback `address-family ipv6 labeled-unicast`, PASS-ALL both directions. Each PE installs a static route toward its attached CE. CEs use static /128 routes via local PE.

**Original user-pasted evidence:**
```text
XR1 show bgp ipv6 unicast 2001:DB8:3300:1::1/128 detail:
Local Label: 24018 (no rewrite)
Advertised to peers: 2.2.2.2
Origin IGP, valid, local, best

XR2 show bgp ipv6 unicast 2001:DB8:3300:1::1/128 detail:
Local Label: 24014 (no rewrite)
1.1.1.1 from 1.1.1.1
Received Label 24018
valid, internal, best, labeled-unicast

XR2 show route ipv6 2001:DB8:3300:1::1/128:
Known via "bgp 65000", distance 200, type internal
via ::ffff:1.1.1.1

R1 ping ipv6 2001:DB8:3300:2::2 source 2001:DB8:3300:1::1:
Success rate is 100 percent (5/5), RTT 44/48/56 ms
R2 ping ipv6 2001:DB8:3300:1::1 source 2001:DB8:3300:2::2:
Success rate is 100 percent (5/5), RTT 44/47/52 ms
```
Initial `show bgp ipv6 labeled-unicast` on XR1 appeared empty and summary reported 0 received, but a detailed IPv6 unicast BGP lookup proved local label allocation and export. 6PE uses global IPv6 routes with IPv4 PE next hops, unlike VPNv6 6VPE. **No full contemporaneous running-config files were available**; no invented full backups or data-plane packet capture.

## Arquivo de evidências CLI

[Saídas do chat com cabeçalhos de comando e resultados selecionados](CLI-USER-EXCERPTS.txt). Trata-se de excertos de CLI original fornecida pelo usuário, com omissões e trechos assinalados, não de transcrição integral ou backup `show running-config`.
