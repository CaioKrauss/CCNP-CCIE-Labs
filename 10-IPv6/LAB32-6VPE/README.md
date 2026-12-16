# LAB 32 — 6VPE IPv6 L3VPN over SR-MPLS

I had an established VPNv6 session with **zero prefixes received**. The local routes weren’t best. I added `label mode per-vrf` under `router bgp 65000 / vrf LAB32-6VPE / address-family ipv6 unicast` on both PEs and checked the remote /64s again.

## My setup on 7 December 2026

R1 — XR1 — XR2 — R2; dedicated VLAN 320 CE–PE links; VRF `LAB32-6VPE`, RT `65000:320`; RD XR1 `65000:321`, XR2 `65000:322`. XR1 CE VLAN `2001:DB8:1320::/64`, XR2 CE VLAN `2001:DB8:2432::/64`; CE Loopback32 prefixes R1 `2001:DB8:320:1::/64`, R2 `2001:DB8:320:2::/64`.

I used VPNv6 iBGP between 1.1.1.1 and 2.2.2.2 and redistributed static and connected routes in the VRF.

## What I saw on the routers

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

Both CEs got **5/5**. On XR1 I could also see received label 24012 and the per-VRF aggregate counter. I didn’t capture packets on the link, so I can’t reconstruct the exact label stack from the LFIB alone.

[Original CLI excerpts](CLI-USER-EXCERPTS.txt) include the commands and selected responses, with omissions marked. I reconstructed the setup from my notes and CLI. I don’t have full running configs from that session.
