# LAB 39 — Multicast VPN over Rosen GRE (Profile 0)

I wanted to follow one multicast echo from R1 to R2 and see what the provider actually carried. R2 joined the group and answered. The surprise was that **one echo produced two replies**. I followed the packet from the customer tables into the Default MDT and compared the two inner IPv4 headers in Wireshark.

| Check | Result |
| --- | --- |
| Default MDT | Operational |
| Control plane | Validated |
| Data plane | Validated with packet duplication |
| Root cause | Unconfirmed |
| Data MDT | Pending |

[Investigation and restoration](TROUBLESHOOTING.md) · [Five original Wireshark images](captures/README.md) · [Router evidence](#router-evidence)

## My topology

![Rosen GRE topology and the two routing contexts](diagrams/rosen-gre.svg)

I used two IOS 7200 CEs running 15.2(4)S7 and two IOS XRv 6.3.1 PEs. I kept the existing parallel core links. The dashed line represents a PIM adjacency across the tunnel.

| Segment | Left endpoint | Right endpoint |
| --- | --- | --- |
| Source site, VLAN 390 | R1 Fa0/0.390 · 10.39.13.1 | XR1 Gi0/0/0/1.390 · 10.39.13.2 |
| Primary core | XR1 Gi0/0/0/0 · 10.0.12.1 | XR2 Gi0/0/0/0 · 10.0.12.2 |
| Secondary core | XR1 Gi0/0/0/2 · 10.0.12.5 | XR2 Gi0/0/0/2 · 10.0.12.6 |
| Receiver site, VLAN 390 | XR2 Gi0/0/0/1.390 · 10.39.24.1 | R2 Fa0/0.390 · 10.39.24.2 |

I used **10.39.1.1** as the source and customer RP. R2 joined **239.39.1.1** on Loopback39 (10.39.2.2). In the provider table, **1.1.1.1** was the RP and the source of the GRE packets I inspected. The provider group was **239.39.0.1**.

## How I built it

1. **Customer routing.** I created `LAB39-MVPN` on both PEs, imported and exported RT `65000:390`, and put the tagged access interfaces in that VRF. I used RD `65000:391` on XR1 and `65000:392` on XR2. Each PE had a static /32 to its local CE loopback. Each CE had a static /32 to the remote loopback via its PE.
2. **VPNv4.** I redistributed connected and static routes into the VRF's IPv4 unicast family under BGP 65000. I checked the remote /32 at each PE before using multicast to test transport.
3. **Provider multicast.** I enabled IPv4 multicast on Loopback0 and both core links, configured the provider RP and used Loopback0 as the MDT source. I enabled the IPv4 MDT address family globally and between the PE loopbacks. The VPNv4 and IPv4 MDT sessions answer different questions here. One carries the customer routes and the other exchanges MDT information.
4. **Default MDT.** In the VRF I enabled the PE access subinterface, set the MDT source and default group, and applied the PIM RPF policy below. The initial XR changes appear at the end of [XR1's transcript](outputs/XR1.txt) and [XR2's transcript](outputs/XR2.txt) under commits `1000000093` and `1000000074`.
5. **Customer multicast.** I enabled IPv4 multicast routing and PIM sparse mode on Loopback39 and Fa0/0.390 on both CEs. ACL 39 scoped the static customer RP to 239.39.1.1. On R2 I added `ip igmp join-group 239.39.1.1` under Loopback39 so the router itself would receive the echoes.

These are the lines I checked on both PEs when tracing the customer RPF decision.

```cisco
route-policy LAB39-RPF
  set core-tree pim-default
end-policy
!
multicast-routing
 vrf LAB39-MVPN
  address-family ipv4
   interface GigabitEthernet0/0/0/1.390
    enable
   !
   mdt source Loopback0
   mdt default ipv4 239.39.0.1
  !
 !
!
router pim
 vrf LAB39-MVPN
  address-family ipv4
   rpf topology route-policy LAB39-RPF
   rp-address 10.39.1.1
```

## What I verified

### Unicast and PIM

R1 reached 10.39.2.2 from 10.39.1.1 with **5/5 replies**, RTT 8/26/92 ms. The VPNv4 detail collected after the test showed XR1 receiving 10.39.2.2/32 from 2.2.2.2 with label 24017 and XR2 receiving 10.39.1.1/32 from 1.1.1.1 with label 24022. Both carried RT 65000:390. These labels belong to that snapshot.

| What I checked | What I saw |
| --- | --- |
| `show pim neighbor` | XR1 learned 10.0.12.2 and 10.0.12.6 on the two core links. XR2 saw the opposite ends. |
| `show pim vrf LAB39-MVPN neighbor` | XR1 saw 10.39.13.1 and XR2 saw 10.39.24.2 on the .390 interfaces. |
| Virtual adjacency | 1.1.1.1 and 2.2.2.2 were neighbors on `mdtLAB39-MVPN`. |
| `show bgp ipv4 mdt summary` | XR1's early sample showed zero prefixes seven seconds into the session. The later sample showed one received prefix. |
| `show ip igmp groups` | R2 listed 239.39.1.1 on Loopback39 with 10.39.2.2 as last reporter. |

### From the shared tree to the SPT

In the first [R2 output](outputs/R2.txt) I saw `(*, 239.39.1.1)` with RP 10.39.1.1. After the probes, R2 also showed `(10.39.1.1, 239.39.1.1)` with flags `LJT`. The T bit and the explicit `SPT SM` entry in [XR2's PIM topology](outputs/XR2.txt) confirmed source-tree state. Since the source was also the RP, I used those flags to identify the transition. The physical path alone would have been ambiguous.

I then compared MRIB interface selection with MFIB forwarding and the explicit RPF lookups.

| Lookup | Expected upstream and observed result |
| --- | --- |
| XR1, customer source | Gi0/0/0/1.390 toward 10.39.13.1. The outgoing customer tree included the MDT. |
| XR2, customer source | `mdtLAB39-MVPN` toward 1.1.1.1. The outgoing interface was Gi0/0/0/1.390. |
| XR2, provider source 1.1.1.1 | Gi0/0/0/0 toward 10.0.12.1 in the default table. |
| R2, customer source | Fa0/0.390 toward 10.39.24.1 via the static /32. |

### What crossed the core

![Provider IPv4, GRE and customer IPv4](captures/03-outer-gre.png)

I could read both address pairs in the same packet. The outer IPv4 header carried protocol 47 and TTL 255. Its total length was 124 bytes. The [inner IPv4 datagram](captures/02-inner-ipv4.png) was 100 bytes. That gives **24 bytes of tunnel overhead** here, comprising 20 bytes of outer IPv4 and 4 bytes of GRE. The 138-byte frame length in the packet list includes another 14 bytes outside the IPv4 packet.

The group was reachable end to end, but delivery was duplicated. [My troubleshooting notes](TROUBLESHOOTING.md) follow the isolated probe, the MFIB discrepancy and the temporary secondary-link test. I have yet to test a Data MDT.

## Router evidence

| Router | Running configuration | Lab transcript and follow-up checks |
| --- | --- | --- |
| R1 | [R1.cfg](configs/R1.cfg) | [Unicast and multicast probes](outputs/R1.txt) |
| XR1 | [XR1.cfg](configs/XR1.cfg) | [Encapsulation, MFIB and commits](outputs/XR1.txt) |
| XR2 | [XR2.cfg](configs/XR2.cfg) | [Decapsulation, RPF and commits](outputs/XR2.txt) |
| R2 | [R2.cfg](configs/R2.cfg) | [IGMP, SPT and packet counters](outputs/R2.txt) |

I collected the four sanitized running configurations on **17 December 2026, 02:03–02:04 São Paulo time (UTC−03)** after multicast had been restored. I disabled pagination, checked each hostname and final `end`, and compared two reads per router. These are complete shared lab snapshots with sensitive values masked. They include unrelated exercises.

The first sections of the output files preserve the CLI excerpts I shared during the lab. The headings give message times in UTC. Some probes overlap or end mid-output, so I kept those boundaries visible. The later sections contain read-only checks through 02:05 local time. XR prints UTC internally. I made no router or topology changes during collection.
