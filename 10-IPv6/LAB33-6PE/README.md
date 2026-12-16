# LAB 33 — 6PE IPv6 labeled-unicast over IPv4/SR-MPLS

After 6VPE, I wanted to carry IPv6 across the same IPv4 core in the global table. My first `show bgp ipv6 labeled-unicast` on XR1 looked empty and the summary showed zero received. I followed the local /128 in the IPv6 unicast detail output instead.

## My setup on 7 December 2026

Global table, no VRF. Topology R1 — XR1 — XR2 — R2. R1 Loopback33 `2001:DB8:3300:1::1/128`, R2 Loopback33 `2001:DB8:3300:2::2/128`. I reused the CE–PE IPv6 links `2001:DB8:13::/64` and `2001:DB8:24::/64`.

XR1/XR2 BGP AS65000: `address-family ipv6 unicast` with `network` for local /128 and `allocate-label all`, neighbor loopback `address-family ipv6 labeled-unicast`, PASS-ALL both directions. Each PE installs a static route toward its attached CE. CEs use static /128 routes via local PE.

## What I saw on the routers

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

I found label **24018** on XR1 and the same received label on XR2. XR2’s own local label was 24014. Both CEs got 5/5, and the IPv4-mapped next hop showed how the remote IPv6 route resolved. I didn’t capture the packets on the wire.

[Original CLI excerpts](CLI-USER-EXCERPTS.txt) include the commands and selected responses, with omissions marked. I reconstructed the setup from my notes and CLI. I don’t have full running configs from that session.
