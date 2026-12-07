# LAB 32 — 6VPE IPv6 L3VPN over SR-MPLS

**2026-12-07. Control and data plane validated.** R1 — XR1 — XR2 — R2; dedicated VLAN 320 CE–PE links; VRF `LAB32-6VPE`, RT `65000:320`; RD XR1 `65000:321`, XR2 `65000:322`. XR1 CE VLAN `2001:DB8:1320::/64`, XR2 CE VLAN `2001:DB8:2432::/64`; CE Loopback32 prefixes R1 `2001:DB8:320:1::/64`, R2 `2001:DB8:320:2::/64`.

VPNv6 iBGP XR1 `1.1.1.1` ↔ XR2 `2.2.2.2`, VRF static/connected redistribution. Initial `show bgp vpnv6 unicast summary` Established with **0 received prefixes**, local prefixes not best. **Resolved with `label mode per-vrf`** under `router bgp 65000 / vrf LAB32-6VPE / address-family ipv6 unicast` on both PEs.

**Original user-pasted evidence:**
```text
XR1 show route vrf LAB32-6VPE ipv6:
B 2001:db8:320:2::/64 [200/0] via ::ffff:2.2.2.2
XR2 show route vrf LAB32-6VPE ipv6:
B 2001:db8:320:1::/64 [200/0] via ::ffff:1.1.1.1
XR1 show bgp vpnv6 unicast rd 65000:322 2001:DB8:320:2::/64 detail:
Received Label 24012
Extended community: RT:65000:320
XR1 show mpls forwarding:
16002 Pop SR Pfx (idx 2) Gi0/0/0/0 10.0.12.2
24017 Aggregate LAB32-6VPE: Per-VRF Aggr[V] LAB32-6VPE 101920 bytes

R1 ping ipv6 2001:DB8:320:2::2 source 2001:DB8:320:1::1:
Success rate is 100 percent (5/5), RTT 40/74/168 ms
R2 ping ipv6 2001:DB8:320:1::1 source 2001:DB8:320:2::2:
Success rate is 100 percent (5/5), RTT 44/48/56 ms
```
`show mpls forwarding` is LFIB evidence, not a wire capture of exact imposed label stack. CE/PE configs were shared as proposed commands and evaluated with operational CLI; **full contemporaneous raw show run files were not available**. No device was remotely changed for documentation.

## Arquivo de evidências CLI

[Saídas do chat com cabeçalhos de comando e resultados selecionados](CLI-USER-EXCERPTS.txt). Trata-se de excertos de CLI original fornecida pelo usuário, com omissões e trechos assinalados, não de transcrição integral ou backup `show running-config`.
