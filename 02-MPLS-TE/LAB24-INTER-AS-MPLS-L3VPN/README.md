# LAB 25 — Inter-AS MPLS L3VPN: Options A, B and adapted C

I kept R1, XR1, XR2 and R2 in place and changed what crossed the AS boundary. With Option A I handed off traffic between VRFs. With Option B I exchanged VPNv4 routes at the border. For my last test I moved VPNv4 peering to the edge PEs.

I got traffic through with Option A and verified both directions with B and my adapted C setup. I’m calling it **adapted C** because I used shared IS-IS, LDP and SR-MPLS/SRMS for transport. I didn’t validate classic Option C with inter-AS BGP-LU.

Documented on 2026-12-01 (America/Sao_Paulo). Router timestamps below are the original UTC timestamps; clock accuracy was not audited. The original conversation is [BGP LU analysis](https://chatgpt.com/c/6b0cfba6-73f0-83e8-8e61-fbdb3779000b). The [Portuguese revision notebook](https://app.notion.com/p/42901f76d928812b931fd8ba3a9fa6c9) contains the same conclusions.

## Evidence and files

- [Four full running-configs and two IOS startup-configs](configs/), collected live after the historical tests.
- [Live CLI, persistence checks, startup differences and collection manifest](evidence/).
- [Historical test excerpts](HISTORICAL-EVIDENCE.md), transcribed from my saved CLI, rather than an assistant's success summary.
- [Detailed documentation](DOCUMENTACAO-PT.md).

The snapshots retain settings from earlier labs. They represent the **combined final state**, not clean per-phase templates. No routing configuration, write memory, commit, failure injection or new ping test was executed during this collection. Terminal length/width were adjusted for capture. Configuration present in a snapshot is confirmed active configuration; it does not prove that every line was introduced in LAB 25. Historical configuration suggestions are only promoted to confirmed state when matching CLI or the collected configuration supports them.

## Topology and addressing

```text
AS65101                 AS65000                         AS65102
R1 ------- XR1 ===================== XR2 ------- R2
3.3.3.3    1.1.1.1                  2.2.2.2      4.4.4.4
   10.0.13.0/30   10.0.12.0/30        10.0.24.0/30
                  10.0.12.4/30
```

| Link | Left interface/address | Right interface/address |
|---|---|---|
| R1–XR1 | R1 Fa0/0, 10.0.13.1/30 | XR1 Gi0/0/0/1, 10.0.13.2/30 |
| XR1–XR2 primary | XR1 Gi0/0/0/0, 10.0.12.1/30 | XR2 Gi0/0/0/0, 10.0.12.2/30 |
| XR1–XR2 alternate | XR1 Gi0/0/0/2, 10.0.12.5/30 | XR2 Gi0/0/0/2, 10.0.12.6/30 |
| XR2–R2 | XR2 Gi0/0/0/1, 10.0.24.1/30 | R2 Fa0/0, 10.0.24.2/30 |
| Option A VLAN 124 | R1 Fa0/0.124, 10.124.0.1/30 | XR1 Gi0/0/0/1.124, 10.124.0.2/30 |

R1/R2 are IOS 15.2 routers; XR1/XR2 configurations identify IOS XR 6.3.1. IS-IS CORE is level 2 throughout the transport. Primary XR interconnect metric is 10, alternate metric 100. XR1 advertises mapping-server entries for 3.3.3.3/32 SID index 3 and 4.4.4.4/32 index 4. LDP is used on the edge links; SR-MPLS is used between the XR routers. Existing SR-TE and other BGP lab settings remain in the snapshots.

**XR1–XR2 is iBGP within AS65000, not an eBGP border.** Options A and B were exercised across R1–XR1 with XR2 as the remote service endpoint. R1 combines edge PE and border roles in B. The adapted C endpoints are R1 and R2; the VRF loopbacks emulate service endpoints, with no separate CE routers.

| VRF / device | RD | Import/export RT | Service loopback |
|---|---|---|---|
| INTER-AS-LAB / R1 | 65101:124 | 65000:124 | Lo124 192.0.2.1/32 |
| INTER-AS-LAB / XR1 | 65000:124 | 65000:124 | Lo124 192.0.2.2/32 |
| INTER-AS-LAB / XR2 | 65000:125 | 65000:124 | Lo124 192.0.2.3/32 |
| INTER-AS-LAB / R2, later C trial | 65102:124 | 65000:124 | Lo124 192.0.2.4/32 |
| OPTION-C / R1 | 65101:300 | 65000:300 | Lo300 192.0.2.11/32 |
| OPTION-C / R2 | 65102:300 | 65000:300 | Lo300 192.0.2.22/32 |

RD distinguishes VPN prefixes; RT controls import/export membership. Matching RT values do not establish a transport path.

## How the three options differ

| Option | Control plane at the border | Lab implementation |
|---|---|---|
| A | IPv4 eBGP per VRF; each side treats the other as a CE | VLAN124 between R1 and XR1; XR1 exchanges VPNv4 internally with XR2 |
| B | Labeled VPNv4 eBGP between ASBRs | R1 10.0.13.1 ↔ XR1 10.0.13.2; XR1 advertises toward XR2 with VPNv4 next-hop-self |
| C | VPNv4 multihop between PEs/RRs; labeled reachability for remote PEs across ASes | R1 Lo0 ↔ R2 Lo0 VPNv4; shared IS-IS/LDP/SRMS transport instead of validated inter-AS BGP-LU |

The reference architecture is [RFC 4364, section 10](https://www.rfc-editor.org/rfc/rfc4364.html#section-10). A classic C transport can use three labels when the core does not know remote PE /32s; three labels are not a universal requirement. This lab does not demonstrate separate provider IGPs or removal of every VPNv4 route from the intermediate routers: A/B and old services coexist.

## Option A — VRF-to-VRF eBGP

The VLAN124 subinterfaces carry ordinary IPv4 in INTER-AS-LAB. The untagged global interfaces keep the shared IGP/MPLS transport. R1's VRF neighbor is 10.124.0.2 in AS65000, advertising 192.0.2.1/32. XR1's matching VRF neighbor is 10.124.0.1 in AS65101, with PASS-ALL in/out and connected redistribution. XR2 imports RT65000:124, uses RD65000:125, connected redistribution and per-VRF label mode. See the full configurations for exact hierarchy.

At 01:58:32, XR2 had the remote routes but no local interface in INTER-AS-LAB. Pings sourced from global Lo0 (2.2.2.2 or `lo0`) returned `%% Invalid source address`. This was a source/VRF mismatch, not proof of broken MPLS forwarding. After Lo124 192.0.2.3/32 was present, XR2 reached R1 .1 with **5/5, 9/11/19 ms**, and XR1 .2 with **5/5, 1/2/9 ms** at 01:59:50–51.

XR2 CEF for .1 used next-hop1.1.1.1 with `{ImplNull 24016}`. At 02:00:34, XR1's VRF CEF used 10.124.0.1 through Gi0/0/0/1.124 with `{None}`. Together these show MPLS transport within AS65000 and an IP handoff on VLAN124. An empty `show mpls forwarding labels 24016` filter was not treated as proof of an absent forwarding entry. The recovered raw A tests directly support these two XR2-originated flows; an independently audited reverse A ping result is not asserted here.

### XR2 configuration inconsistency and missing policy

An XR2 commit at 01:50 was rejected because running and persistent configuration were inconsistent. `show configuration failed` returned no failed configuration; `show configuration inconsistency` was rejected as invalid syntax. The supported checks were `show configuration persistent diff`, `show configuration history alarm` and `show configuration commit list`.

The earlier persistent diff contained PASS-ALL, LAB21-R2-OUT, LAB21-RTBH-IN, LAB22-DROP-OUT and EBGP-R2-ECMP-IN. The alarm was raised at 01:14:32, before the documented A work. The historical advice mentioned `clear configuration inconsistency`; the recovered material does not include its execution echo. The newly collected alarm history confirms **cleared at 01:53:00**.

At 01:56:22, `show running-config route-policy PASS-ALL` returned `% No such configuration item(s)` although the Established BGP session still referenced it. Restoring the policy was suggested:

```text
route-policy PASS-ALL
 pass
end-policy
```

The historical guidance also proposed soft inbound refreshes for VPNv4 and labeled-unicast. At 01:57:20 XR2 showed the VPN routes, and the live snapshot confirms PASS-ALL now exists. The exact refresh command execution is not independently captured. **The four other policies remain absent from the live XR2 configuration while still referenced.** Their prior definitions and the risk to earlier labs are recorded below; no recovery edit was made during documentation.

## Option B — VPNv4 at the border

Confirmed R1 configuration includes:

```text
router bgp 65101
 address-family vpnv4
  neighbor 10.0.13.2 activate
  neighbor 10.0.13.2 send-community extended
 exit-address-family
```

XR1 neighbor10.0.13.1 remote-as65101 has `address-family vpnv4 unicast` with PASS-ALL in/out. The existing R1–XR1 LDP session was Oper. A failed input concatenated two neighbor commands on one line; that parser error did not prove the IOS image lacked VPNv4 support. The active R1 interface snapshot contains both `mpls ip` and `mpls bgp forwarding`.

### My first failure — the wrong next hop toward XR2

At 02:11:23 XR2's VRF CEF for 192.0.2.1/32 recursed through 10.0.13.1/32, unresolved, with label23 and drop forwarding. Pings failed in both directions; traceroute returned stars. XR1's advertisement still carried next-hop10.0.13.1 at 02:13:56. `next-hop-self` under IPv4 unicast did not affect the VPNv4 AF. The corrected hierarchy, confirmed in the live snapshot, is:

```text
router bgp 65000
 neighbor 2.2.2.2
  address-family vpnv4 unicast
   next-hop-self
```

XR2 then resolved the service through 1.1.1.1 with `{ImplNull 24018}`. That fixed one recursion, but traffic still failed (0/10 at 02:19); a working VPNv4 next-hop at XR2 was insufficient.

### Why I checked the border peer on XR1 next

At 02:21:42 XR1's service CEF still recursed through unresolved 10.0.13.1/32 with label23. XR2→XR1 global ping was already 5/5 and inter-router interfaces showed no errors. The case-specific correction was an explicit host route, confirmed in the final running-config:

```text
router static
 address-family ipv4 unicast
  10.0.13.1/32 GigabitEthernet0/0/0/1
```

This is evidence for this image and topology, not a universal prescription to add interface-only static routes to all Ethernet BGP peers. After the correction, XR2 .3→R1 .1 was **5/5, 9/9/9 ms**; R1 .1→XR2 .3 was **5/5, 52/55/60 ms**.

R1 label23 for .1 in INTER-AS-LAB showed 1000 bytes. XR1 at 02:24:32 showed label24018→23 for RD65101:124:.1, 32240 bytes; label24019 Pop for10.0.13.1/32, 37510 bytes; label24017→24011 for RD65000:125:.3, 130076 bytes. The path selection and VPN labels support B forwarding even though A configuration remained. These counters are snapshots, not isolated packet-by-packet deltas or a capture of both directions.

## Adapted Option C — direct PE VPNv4, existing MPLS transport

### BGP-LU trial and its limit

The earlier XR1–R1 labeled-unicast AF showed `(NoNeg)`. After the IOS `send-label` configuration, the AF negotiated, but XR1 still received no loopback route through that labeled AF. Adding `network 3.3.3.3 mask 255.255.255.255` put the loopback in R1's BGP table, yet its labels were `nolabel/nolabel`; XR1 learned it via IPv4 unicast while its LU neighbor route listing was empty. `send-label explicit-null` was also tried: the neighbor output acknowledged explicit-null, but the prefix remained unlabeled. The final R1 snapshot retains plain `send-label`, not explicit-null, and no BGP network statement for 3.3.3.3/32.

XR1 still advertised the separate LAB 24 prefix203.0.113.24/32 with label3 toward XR2. That does not prove a working LU path for the PE loopback. The evidence does **not** establish a general IOS-image limitation or a complete root cause for the LU trial. AF negotiation, prefix advertisement, label allocation and LFIB programming are separate checks.

### Direct VPNv4 session and service

R1 neighbor4.4.4.4 uses AS65102, Lo0 update-source and ebgp-multihop10. R2 neighbor3.3.3.3 uses AS65101 with the same update-source and multihop. The neighbors are disabled in IPv4 unicast and activated in VPNv4 with extended communities.

```text
! R1, confirmed current configuration
router bgp 65101
 neighbor 4.4.4.4 remote-as 65102
 neighbor 4.4.4.4 ebgp-multihop 10
 neighbor 4.4.4.4 update-source Loopback0
 address-family ipv4
  no neighbor 4.4.4.4 activate
 exit-address-family
 address-family vpnv4
  neighbor 4.4.4.4 activate
  neighbor 4.4.4.4 send-community extended
 exit-address-family
 address-family ipv4 vrf OPTION-C
  network 192.0.2.11 mask 255.255.255.255
 exit-address-family
```

An initial trial reused INTER-AS-LAB (.1↔.4), overlapping A/B route exchange. Its pings failed. A separate OPTION-C VRF with RT65000:300 and .11/.22 endpoints removed that service overlap, but did not by itself fix transport: R2 still had a BGP route to .11 via3.3.3.3 and ping0/5.

The existing transport did reach the global loopbacks: R1→4.4.4.4 from3.3.3.3 was5/5,52/58/64ms; R2→3.3.3.3 from4.4.4.4 was5/5,52/53/56ms. These IP tests alone did not validate a stacked VPN packet. R2's service CEF imposed transport24008 plus VPN25, while R1 label25 for .11 in OPTION-C had zero bytes before recovery.

### Critical transport correction

At 02:43:12 XR1 label16003 was `Unlabelled`. At 02:49:09 XR1 CEF for3.3.3.3/32 showed `bgp-ext` through10.0.13.1 and `{ImplNull None}`. The proposed correction removed the experimental BGP origination of R1's transport loopback:

```text
configure terminal
router bgp 65101
 no network 3.3.3.3 mask 255.255.255.255
end
```

The command's execution echo is not available, but **the collected R1 configuration confirms its absence**, and the immediate historical RIB/LFIB confirms the resulting transport state. At02:49:44 XR1 selected IS-IS CORE, distance115, metric10, level2, labeledSR(SRMS), via10.0.13.1/Gi0/0/0/1. Label16003 became Pop (101bytes), and24006 was Pop for3.3.3.3/32. Both final OPTION-C pings passed.

This documents route selection/label programming interference in this experiment; it does not mean BGP inherently breaks SRMS. No packet capture was taken to identify the exact discard operation on the wire.

### Label path supported by CEF/LFIB

```text
R2 -- [24008,25] --> XR2 -- [16003,25] --> XR1 -- [25] --> R1
     impose                  swap                  pop       VPN lookup
```

This is a reconstruction from programmed forwarding entries, **not a packet capture**. Label25 is the R1 VPN label for192.0.2.11/32 in the captured state. XR2's24008→16003 and XR1's16003 Pop provide transport; R1 terminates the VPN label. Labels are locally significant and can change. An identically numbered label on another router does not necessarily have the same meaning. `ImplNull` in CEF describes PHP behavior; label3 is not transmitted as an MPLS header. An `Unlabelled` entry must be interpreted in its specific recursion/stack context, not equated automatically with a safe single-label pop.

## Historical tests

| Phase / direction | Source → destination | Success | RTT min/avg/max ms |
|---|---|---|---|
| A, XR2→R1 | .3→.1 in INTER-AS-LAB | 5/5 | 9/11/19 |
| A, XR2→XR1 | .3→.2 in INTER-AS-LAB | 5/5 | 1/2/9 |
| B, XR2→R1 | .3→.1 in INTER-AS-LAB | 5/5 | 9/9/9 |
| B, R1→XR2 | .1→.3 in INTER-AS-LAB | 5/5 | 52/55/60 |
| C, R2→R1 | .22→.11 in OPTION-C | 5/5 | 40/51/56 |
| C, R1→R2 | .11→.22 in OPTION-C | 5/5 | 48/55/60 |

All abbreviated service addresses are192.0.2.x. Passing ICMP establishes reachability at the recorded time, not throughput, convergence, maximum MTU, inter-VRF isolation or reboot persistence. No failover or maximum-size DF test was captured for LAB 25.

## What I found when I compared the saved configs

Four complete running-configs were captured on2026-12-01 around00:05–00:06 America/Sao_Paulo (XR output03:06UTC). Collection completeness was checked using hostname and terminal `end`. Original file hashes are in the manifest; published hashes are in SHA256SUMS. The initial full VPNv4 table responses were cut short by the console prompt detector on some devices. They are preserved as partial evidence; all four tables were recollected with strict hostname prompt matching in the separately timestamped `*-vpnv4-supplement.txt` files. Configuration snapshots were complete and were not affected.

| Device | Active snapshot | Persistence evidence |
|---|---|---|
| R1 | A/B configuration and OPTION-C present; no BGP network3.3.3.3 | Startup differs and lacks LAB 25 VRFs and direct VPNv4 peer |
| R2 | INTER-AS-LAB trial plus OPTION-C and direct VPNv4 peer | Startup differs and lacks LAB 25 VRFs/direct VPNv4 peer |
| XR1 | VPNv4 next-hop-self and10.0.13.1/32 static present | Persistent diff empty; no history alarms returned |
| XR2 | INTER-AS-LAB andPASS-ALL present | Persistent diff empty; inconsistency alarm cleared01:53UTC |

**Backing up a running-config is not saving it to startup.** R1/R2 would not retain the current lab from the captured startup alone. No save was performed, and no reload was tested. An empty XR persistent diff also does not prove old policies were restored correctly.

### Prior-lab policy drift found on XR2

The full running-config defines PASS-ALL only, but references these missing policies:

| Missing policy | Referenced location | Historical persistent-diff behavior |
|---|---|---|
| LAB21-RTBH-IN | neighbor1.1.1.1 IPv4 unicast inbound | community65000:666 → discard next-hop; else pass |
| LAB22-DROP-OUT | neighbor1.1.1.1 IPv4 flowspec outbound | drop |
| EBGP-R2-ECMP-IN | neighbor10.0.24.2 IPv4 unicast inbound |198.51.100.0/24 → local-preference200; pass |
| LAB21-R2-OUT | neighbor10.0.24.2 IPv4 unicast outbound |198.51.100.77/32 → drop; else pass |

These are historical descriptions for review, not freshly restored configuration or proof that older labs remain operational. Earlier repository snapshots and Notion pages were preserved. Repairing this device drift is separate from collecting/documenting LAB 25; no automatic policy recreation was attempted.

## Checks I’ll run next time

The captured commands and responses are in each device's live CLI file. The following checks are a reusable review sequence, **not a claim that all were rerun during collection**:

1. Verify interfaces, IS-IS adjacency, global loopback route and LDP/SR LFIB.
2. Verify the correct BGP AF, its policies and accepted/advertised prefixes.
3. Check RD/RT, VRF route and source-interface membership.
4. Follow service next-hop recursion on every router, not only the ingress PE.
5. Correlate imposed VPN/transport labels with downstream LFIB and then ping both directions.
6. Compare active configuration with startup/persistent state separately.

```text
! IOS
show ip bgp vpnv4 all summary
show ip bgp vpnv4 all
show ip route vrf OPTION-C
show ip cef vrf OPTION-C 192.0.2.11 detail
show mpls forwarding-table
show startup-config
! IOS XR
show bgp vpnv4 unicast summary
show bgp ipv4 labeled-unicast summary
show bgp vpnv4 unicast
show route vrf INTER-AS-LAB
show cef vrf INTER-AS-LAB 192.0.2.1/32 detail
show route 3.3.3.3/32
show mpls forwarding
show configuration persistent diff
show configuration history alarm
```

## What I retain for the exam

- Established BGP does not prove accepted routes, usable next-hop recursion or packet delivery.
- Apply next-hop-self under the AF that carries the service.
- A ping source must belong to the selected VRF.
- A negotiated LU AF is insufficient without the required prefix and usable label.
- Keep service and transport diagnoses separate; a new VRF does not repair a transport defect.
- Inspect route selection when an experimental BGP announcement competes with the established IGP/SR path.
- Preserve historical failed tests and old snapshots; do not relabel a working adapted C experiment as classic C.

The part I’ll check first next time is next-hop reachability. I could exchange VPNv4 routes and still have a broken service if the receiving PE couldn’t resolve the transport path. That’s why I kept the failed attempts next to the working configurations.
