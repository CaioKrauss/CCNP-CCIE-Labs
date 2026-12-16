# LAB 25 — Inter-AS MPLS L3VPN: Options A, B and adapted C

Record consolidated on 2026-12-01, America/Sao_Paulo. CLI timestamps remain in UTC; router clock accuracy was not audited.

## Lab result

**Option A traffic confirmed; bidirectional pings confirmed for Option B and adapted Option C.** Recovering older turns from the BGP LU analysis conversation made it possible to document configurations, failures and fixes. The later collection added four real running-configs, R1/R2 startup-configs and XR persistence checks.

**Classic Option C with BGP-LU between independent domains was not validated.** The working result uses direct MP-eBGP VPNv4 between R1/R2 over shared IS-IS, LDP and SR-MPLS/SRMS transport.

Historical outputs are CLI pasted by the user in the chat. Backups were collected later from the combined state, with earlier lab configurations still present. Assistant suggestions are considered confirmed configuration only when supported by matching CLI or a snapshot. No routing changes, write memory, commit, reload or new pings were performed during collection; only terminal pagination/width adjustments and read-only commands.

## Topology and roles

```text
AS65101                    AS65000                         AS65102
R1 -------- XR1 ====================== XR2 -------- R2
3.3.3.3     1.1.1.1                   2.2.2.2       4.4.4.4
    10.0.13.0/30     10.0.12.0/30         10.0.24.0/30
                    10.0.12.4/30
```

| Link | Left side | Right side |
| --- | --- | --- |
| R1–XR1 | R1 Fa0/0 10.0.13.1/30 | XR1 Gi0/0/0/1 10.0.13.2/30 |
| XR1–XR2 primary | XR1 Gi0/0/0/0 10.0.12.1/30 | XR2 Gi0/0/0/0 10.0.12.2/30 |
| XR1–XR2 alternate | XR1 Gi0/0/0/2 10.0.12.5/30 | XR2 Gi0/0/0/2 10.0.12.6/30 |
| XR2–R2 | XR2 Gi0/0/0/1 10.0.24.1/30 | R2 Fa0/0 10.0.24.2/30 |
| Option A VLAN 124 | R1 Fa0/0.124 10.124.0.1/30 | XR1 Gi0/0/0/1.124 10.124.0.2/30 |

R1/R2 run IOS 15.2; XR1/XR2 snapshots identify IOS XR 6.3.1. Transport uses level-2 IS-IS CORE. The XR interconnects have metrics 10 and 100. Edge links use LDP, while the XR interconnects use SR-MPLS. XR1's mapping server advertises 3.3.3.3/32 → index 3 and 4.4.4.4/32 → index 4.

**XR1–XR2 is iBGP in AS65000.** The border examined in Options A/B is R1–XR1, with XR2 as the remote endpoint. R1 combines PE and border roles in B. In adapted C, R1/R2 are the PEs and VRF loopbacks emulate service endpoints. This scenario has no separate CEs.

| VRF / device | RD | Import/export RT | Endpoint |
| --- | --- | --- | --- |
| INTER-AS-LAB / R1 | 65101:124 | 65000:124 | Lo124 192.0.2.1/32 |
| INTER-AS-LAB / XR1 | 65000:124 | 65000:124 | Lo124 192.0.2.2/32 |
| INTER-AS-LAB / XR2 | 65000:125 | 65000:124 | Lo124 192.0.2.3/32 |
| INTER-AS-LAB / R2, later C trial | 65102:124 | 65000:124 | Lo124 192.0.2.4/32 |
| OPTION-C / R1 | 65101:300 | 65000:300 | Lo300 192.0.2.11/32 |
| OPTION-C / R2 | 65102:300 | 65000:300 | Lo300 192.0.2.22/32 |

RD distinguishes VPNv4 prefixes; RT controls import/export. Matching RT values do not guarantee working transport.

## Review comparison

| Option | Interdomain exchange | Implementation in this lab |
| --- | --- | --- |
| A | IPv4/eBGP per VRF; each border treats the other as a CE | VLAN124 R1–XR1; internal VPNv4 transport to XR2 |
| B | Labeled VPNv4 between ASBRs | R1–XR1 over the global link; XR1 uses VPNv4 next-hop-self toward XR2 |
| Classic C | Multihop VPNv4 between PEs/RRs; labeled PE reachability across ASes | Not completed with BGP-LU in this experiment |
| Adapted C | Direct VPNv4 between R1/R2 | Shared IS-IS/LDP/SR/SRMS transport validated by tests |

Conceptual reference: [RFC 4364, section 10](https://www.rfc-editor.org/rfc/rfc4364.html#section-10). C may require three labels when the core does not know the remote /32s, but this is not a universal requirement. A/B and earlier services remain configured; this lab did not demonstrate removal of all VPNv4 routes from intermediate routers or separation of provider IGPs.

## Option A — VRF-to-VRF with eBGP

VLAN124 was added to the physical R1–XR1 link, preserving untagged global transport. Excerpts confirmed in the backups:

```text
! R1
ip vrf INTER-AS-LAB
 rd 65101:124
 route-target export 65000:124
 route-target import 65000:124
interface FastEthernet0/0.124
 encapsulation dot1Q 124
 ip vrf forwarding INTER-AS-LAB
 ip address 10.124.0.1 255.255.255.252
interface Loopback124
 ip vrf forwarding INTER-AS-LAB
 ip address 192.0.2.1 255.255.255.255
router bgp 65101
 address-family ipv4 vrf INTER-AS-LAB
  network 192.0.2.1 mask 255.255.255.255
  neighbor 10.124.0.2 remote-as 65000
  neighbor 10.124.0.2 activate
 exit-address-family
```

```text
! XR1: excerpts from the active hierarchy
vrf INTER-AS-LAB
 address-family ipv4 unicast
  import route-target
   65000:124
  export route-target
   65000:124
interface GigabitEthernet0/0/0/1.124
 vrf INTER-AS-LAB
 ipv4 address 10.124.0.2 255.255.255.252
 encapsulation dot1q 124
interface Loopback124
 vrf INTER-AS-LAB
 ipv4 address 192.0.2.2 255.255.255.255
router bgp 65000
 vrf INTER-AS-LAB
  rd 65000:124
  address-family ipv4 unicast
   redistribute connected
  neighbor 10.124.0.1
   remote-as 65101
   address-family ipv4 unicast
    route-policy PASS-ALL in
    route-policy PASS-ALL out
```

On XR2: a VRF with the same RT65000:124, RD65000:125, Loopback124 192.0.2.3/32, `redistribute connected` and `label mode per-vrf`. The internal VPNv4 session uses loopbacks 1.1.1.1/2.2.2.2.

### XR2 configuration failure

At 01:50, the commit was blocked by an inconsistency between running and persistent configuration. `show configuration failed` returned no failed configuration; `show configuration inconsistency` was not accepted by this CLI. Useful commands were `show configuration persistent diff`, `show configuration history alarm` and `show configuration commit list`.

The diff showed PASS-ALL and four policies from earlier labs. The alarm had been raised at 01:14:32. The conversation proposed `clear configuration inconsistency`; its execution echo was not recovered, but the current collection confirms the alarm cleared at 01:53:00.

At 01:56:22, `show running-config route-policy PASS-ALL` returned `% No such configuration item(s)`, although the Established BGP session still referenced that policy. Restoration was proposed:

```text
route-policy PASS-ALL
 pass
end-policy
```

`clear bgp vpnv4 unicast 1.1.1.1 soft in` and `clear bgp ipv4 labeled-unicast 1.1.1.1 soft in` were also suggested. No audited execution echo is available for these refreshes. At 01:57:20, XR2 began showing 10.124.0.0/30, 192.0.2.1/32 and 192.0.2.2/32 in VPNv4/the VRF. The current backup confirms PASS-ALL exists. The other four policies remain absent and are discussed under caveats.

### The ping source must belong to the VRF

At 01:58:32, XR2 had the routes but no local interface in INTER-AS-LAB. `source 2.2.2.2` and `source lo0` returned `%% Invalid source address`: Lo0 belongs to the global table. After creating Lo124 192.0.2.3/32 in the VRF:

- XR2 .3→R1 .1: **5/5, RTT9/11/19ms**,01:59:50.
- XR2 .3→XR1 .2: **5/5, RTT1/2/9ms**,01:59:51.

XR2 CEF for .1 imposed `{ImplNull 24016}` via 1.1.1.1. At 02:00:34, XR1 CEF exited subinterface 124 toward 10.124.0.1 with `{None}`, consistent with Option A's IP handoff. An empty filtered query for label 24016 was not treated as proof that the entry was absent. The two tests above are the directly recovered Option A pings; no reverse-test RTT is invented.

## Option B — MP-eBGP VPNv4 between border routers

VPNv4 was added to the global R1 10.0.13.1/AS65101 ↔ XR1 10.0.13.2/AS65000 session. On R1, `neighbor 10.0.13.2 activate` and `send-community extended` belong under `address-family vpnv4`. On XR1, neighbor 10.0.13.1 has `address-family vpnv4 unicast` with PASS-ALL in/out. R1–XR1 LDP was Oper; the current R1 snapshot contains `mpls ip` and `mpls bgp forwarding` on Fa0/0.

One attempt pasted two `neighbor` commands on the same line and was rejected. This was an input error, not evidence of missing VPNv4 support. Option A configuration was not removed.

### First problem: incorrect next-hop on XR2

At 02:11:23, XR2 VRF CEF for 192.0.2.1/32 recursed through unresolved 10.0.13.1/32, with label 23 and drop forwarding. Pings failed in both directions and traceroute showed asterisks. At 02:13:56, XR1 still advertised next-hop 10.0.13.1.

`next-hop-self` was configured only in the IPv4 AF; it had to be applied in the AF carrying the service. Hierarchy confirmed in the backup:

```text
router bgp 65000
 neighbor 2.2.2.2
  address-family vpnv4 unicast
   next-hop-self
```

XR2 then used 1.1.1.1 and `{ImplNull 24018}`. Nevertheless, the result was **0/10 at 02:19**, so ingress resolution did not complete the diagnosis.

### Second problem: recursion on XR1 itself

At 02:21:42, XR1 still had unresolved recursion for 10.0.13.1/32 with label 23. Global XR2→XR1 ping was already 5/5, 1/1/1 ms, and the inspected interfaces had no errors. The scenario-specific fix was:

```text
router static
 address-family ipv4 unicast
  10.0.13.1/32 GigabitEthernet0/0/0/1
```

The route is present in the collected running-config. This workaround is not a universal requirement for every Ethernet peering or XR release.

After the fix:

- XR2 .3→R1 .1: **5/5,9/9/9ms**,02:23:10.
- R1 .1→XR2 .3: **5/5,52/55/60ms**.
- R1 label 23 for .1 in INTER-AS-LAB: 1000 bytes.
- XR1 at 02:24:32: 24018→23 for RD65101:124:.1, 32240 bytes; 24019 Pop for 10.0.13.1/32, 37510 bytes; 24017→24011 for RD65000:125:.3, 130076 bytes.

The selected routes/labels support B forwarding despite A remaining configured. Counters are snapshots, without per-flow isolation or packet captures.

## Adapted Option C — separating service and transport

### BGP-LU trial

The XR1–R1 labeled-unicast AF initially showed `(NoNeg)` and negotiated after `send-label`. Even so, XR1 did not receive the expected loopback through LU. When `network 3.3.3.3 mask 255.255.255.255` was announced, R1 showed the local BGP prefix with `nolabel/nolabel`; XR1 learned it through IPv4 unicast, while the LU neighbor route listing remained empty.

`send-label explicit-null` was also tested; the neighbor detail acknowledged explicit-null, but the prefix remained unlabeled. The final state retains ordinary `send-label`. The LAB 24 advertisement of 203.0.113.24/32 with label 3 between the XRs does not prove LU transport for 3.3.3.3/32. The evidence does not establish a universal IOS-image limitation or a definitive root cause for the LU trial.

### Direct VPNv4 session and dedicated VRF

R1↔R2 uses multihop eBGP between 3.3.3.3/4.4.4.4, Loopback0 update-source and `ebgp-multihop 10`. Peers are disabled in IPv4 unicast and enabled in VPNv4 with extended communities. Confirmed R1 excerpt:

```text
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

R2 uses the inverse: neighbor 3.3.3.3, remote-as 65101, network 192.0.2.22/32 in OPTION-C. RDs are 65101:300/65102:300 and RT is 65000:300.

The first attempt reused INTER-AS-LAB (.1↔.4), alongside A/B routes; pings failed. OPTION-C isolated the service but did not fix transport by itself: R2 had .11 via 3.3.3.3 and still failed 0/5. R1/R2 already reached the global loopbacks: 5/5 both ways, RTTs 52/58/64 ms and 52/53/56 ms. Global IP ping does not prove delivery of a packet carrying a VPN label stack.

R2 service CEF imposed 24008 and 25; on R1, label 25 for 192.0.2.11/32 in OPTION-C had 0 bytes before recovery. In the initial .4 test, R2's label 22 counter remained at 500 bytes while the reverse ping failed; this was not treated as a successful traffic delta.

### Decisive fix: restore IS-IS/SRMS resolution

At 02:43:12, XR1 LFIB showed 16003 as `Unlabelled`. At 02:49:09, `show cef 3.3.3.3/32 detail` showed `bgp-ext`, via 10.0.13.1, context-label 16003 and `{ImplNull None}`. The proposed fix was to remove experimental BGP origination of R1's loopback:

```text
configure terminal
router bgp 65101
 no network 3.3.3.3 mask 255.255.255.255
end
```

The execution echo is unavailable, but **the final backup confirms that this network statement is absent**. The immediately following sequence confirms the result:

```text
RP/0/0/CPU0:XR1#show route 3.3.3.3/32
Tue Dec  1 02:49:44.123 UTC
Routing entry for 3.3.3.3/32
  Known via "isis CORE", distance 115, metric 10, labeled SR(SRMS), type level-2
  Installed Dec  1 02:49:36.693 for 00:00:07
  Routing Descriptor Blocks
    10.0.13.1, from 3.3.3.3, via GigabitEthernet0/0/0/1
      Route metric is 10
  No advertising protos.
```

At 02:49:44.813, 16003 was Pop via Gi0/0/0/1→10.0.13.1, 101 bytes; 24006 was also Pop for 3.3.3.3/32. Final OPTION-C pings succeeded in both directions.

This is an interaction between route selection and label programming in this topology, not a rule that BGP breaks SRMS. Without a link capture, the exact drop point of each packet cannot be asserted.

### Stack reconstructed from CEF/LFIB

```text
R2  -- [24008,25] --> XR2
XR2 -- [16003,25] --> XR1
XR1 -- [25] -------> R1
R1  -- terminates 25 -> VRF OPTION-C
```

This represents observed forwarding entries, not a capture. 24008 is the transport label received by XR2 for the path to 3.3.3.3/32; XR2 swaps it to 16003, and XR1 pops transport while preserving VPN label 25 for R1. Labels have local significance and can change; 24008 on XR1 need not mean the same thing as 24008 on XR2. `ImplNull` describes PHP, not label 3 transmitted in a packet. Interpret `Unlabelled` together with recursion and the stack, rather than automatically equating it to safely popping only one label.

## Consolidated historical tests

| Phase / direction | Source → destination | Result | RTT min/avg/max |
| --- | --- | --- | --- |
| A: XR2→R1 |192.0.2.3→192.0.2.1 |5/5 |9/11/19ms |
| A: XR2→XR1 |192.0.2.3→192.0.2.2 |5/5 |1/2/9ms |
| B: XR2→R1 |192.0.2.3→192.0.2.1 |5/5 |9/9/9ms |
| B: R1→XR2 |192.0.2.1→192.0.2.3 |5/5 |52/55/60ms |
| C: R2→R1 |192.0.2.22→192.0.2.11 |5/5 |40/51/56ms |
| C: R1→R2 |192.0.2.11→192.0.2.22 |5/5 |48/55/60ms |

```text
R2#ping vrf OPTION-C 192.0.2.11 source 192.0.2.22
Sending 5, 100-byte ICMP Echos to 192.0.2.11, timeout is 2 seconds:
Packet sent with a source address of 192.0.2.22
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 40/51/56 ms

R1#ping vrf OPTION-C 192.0.2.22 source 192.0.2.11
Sending 5, 100-byte ICMP Echos to 192.0.2.22, timeout is 2 seconds:
Packet sent with a source address of 192.0.2.11
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 48/55/60 ms
```

Convergence, failover, throughput, maximum DF MTU, inter-VRF isolation and reboot survival were not validated. A 100-byte test does not establish MTU support for the entire MPLS stack.

## Collected configurations and persistence

Collection took place on 2026-12-01 around 00:05–00:06 America/Sao_Paulo; the XRs recorded 03:06 UTC. All four files passed hostname and final `end` checks. These are complete received running-config snapshots, preserving other lab state. The manifest records provenance and SHA256; published files have their own checksum list. Some initial VPNv4 table responses were truncated by the collector's prompt detector. Originals were retained as partial evidence, and all four tables were collected again with exact hostname detection in separately timestamped `*-vpnv4-supplement.txt` files. Configuration snapshots were complete and unaffected.

| Device | Confirmed running state | Observed persistence |
| --- | --- | --- |
| R1 | A/B and OPTION-C; peer 4.4.4.4; no network 3.3.3.3 | Old startup, without LAB 25 VRFs or direct VPNv4 peer |
| R2 | INTER-AS-LAB and OPTION-C; peer 3.3.3.3 | Old startup, without LAB 25 VRFs or direct VPNv4 peer |
| XR1 | VPNv4 next-hop-self; static 10.0.13.1/32 | Empty persistent diff; no alarm records |
| XR2 | INTER-AS-LAB and PASS-ALL | Empty persistent diff; alarm cleared at 01:53 UTC |

**A running-config backup is not a startup save.** No write memory was executed; R1/R2 are not claimed to preserve LAB 25 after reload. An empty persistent diff on XR2 does not mean earlier policies are correct or restored.

### Caveat: four earlier policies missing on XR2

The current running-config defines PASS-ALL but still references:

| Missing policy | Referenced location | Behavior described in historical diff |
| --- | --- | --- |
| LAB21-RTBH-IN | neighbor 1.1.1.1 IPv4 unicast in | community 65000:666 → next-hop discard; otherwise pass |
| LAB22-DROP-OUT | neighbor1.1.1.1 IPv4 flowspec out | drop |
| EBGP-R2-ECMP-IN | neighbor10.0.24.2 IPv4 unicast in |198.51.100.0/24 → local-pref200; pass |
| LAB21-R2-OUT | neighbor 10.0.24.2 IPv4 unicast out | 198.51.100.77/32 → drop; otherwise pass |

These findings document device-state drift from previous labs, not restored commands. Earlier pages and backups were preserved. No policy was recreated automatically, and earlier labs are not claimed to remain operational.

## Troubleshooting order and commands

1. Interfaces, IS-IS and transport-loopback reachability.
2. LDP/SR/LFIB for those loopbacks.
3. Correct BGP AF, existing policies, received/advertised prefixes.
4. RD/RT, VRF route and a ping source belonging to that VRF.
5. Next-hop recursion on every router, including the egress border.
6. VPN label + transport label, downstream LFIB and bidirectional testing.
7. Startup/commit persistence, assessed separately from successful traffic.

Evidence files contain commands actually executed during collection and their responses. The following list is a review procedure, not a claim that every command was rerun:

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

## Active review

1. **Is Established enough?** No: AF negotiation, route acceptance, recursion, labels and traffic are separate checks.
2. **Why did the first next-hop-self fail to fix the issue?** It was under IPv4 while the service route was VPNv4; faulty recursion also remained on XR1.
3. **Why did the VRF ping sourced from 2.2.2.2 fail?** The source belonged to the global table.
4. **Why did creating OPTION-C not fix everything immediately?** It separated the A/B service, but the transport defect remained.
5. **Why adapted C?** Direct VPNv4 between PEs, but shared IGP/LDP/SRMS transport; complete inter-AS LU was not demonstrated.
6. **What changed on XR1 after removing the loopback announcement?** 3.3.3.3/32 returned to IS-IS/SRMS and 16003 to Pop; pings succeeded.
7. **Are configurations saved for reload?** Backups exist, but R1/R2 startup differs. XRs have empty persistent diffs; no reboot was tested.

## Sources, attachments and preservation

- [BGP LU analysis conversation](https://chatgpt.com/c/6b0cfba6-73f0-83e8-8e61-fbdb3779000b): historical CLI, tests and guidance; unconfirmed guidance remains explicitly identified.
- [GitHub — complete guide and attachments](https://github.com/CaioKrauss/CCNP-CCIE-Labs/tree/main/02-MPLS-TE/LAB24-INTER-AS-MPLS-L3VPN).
- [Four running-configs and two startup-configs](https://github.com/CaioKrauss/CCNP-CCIE-Labs/tree/main/02-MPLS-TE/LAB24-INTER-AS-MPLS-L3VPN/configs).
- [Current CLI, persistence, differences and manifest](https://github.com/CaioKrauss/CCNP-CCIE-Labs/tree/main/02-MPLS-TE/LAB24-INTER-AS-MPLS-L3VPN/evidence).
- [Historical CLI excerpts](https://github.com/CaioKrauss/CCNP-CCIE-Labs/blob/main/02-MPLS-TE/LAB24-INTER-AS-MPLS-L3VPN/HISTORICAL-EVIDENCE.md).
- [RFC 4364, section 10](https://www.rfc-editor.org/rfc/rfc4364.html#section-10), conceptual reference.

The first note contained only the final five turns. This revision replaces that retrieval limitation with recovered history and real device collection. Independent complete snapshots of each A/B phase are unavailable; backups represent the final combined state. Earlier lab pages and files were not overwritten.
