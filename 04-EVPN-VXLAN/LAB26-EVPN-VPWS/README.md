# LAB 26 — EVPN VPWS | IOS XR 6.3.1 in EVE-NG

**Control plane validated; data plane not validated.** Historical evidence records BGP EVPN Established, received Route Type 1 and EVPN xconnect UP, but CE–CE pings had 0% success. Switching to LDP VPWS produced the same reported failure. The current collection confirms **LDP** xconnect UP on both PEs and zero L2VPN counters; it is not a fresh validation of the EVPN xconnect.

Published on 2026-12-02, America/Sao_Paulo. Console collection took place between 22:56 and 22:57; devices recorded 2026-12-03, 01:56–01:57 UTC. Clocks were not audited.

## Evidence scope and integrity

Four complete `show running-config` outputs were collected directly from EVE-NG consoles, together with operational state and historical IOS XR commit changes. The active state was already the LDP test. No configuration changes, rollback, commit, startup-config save or reboot occurred during collection. Only terminal pagination/width adjustments and read-only commands.

**Update on 2026-12-03:** three original Wireshark screenshots and historical BGP EVPN, Route Type 1, xconnect UP, 0% ping and zero-counter outputs were recovered from the conversation through the browser. Images were preserved without editing. Historical logs are separate from the later LDP collection. See [provenance and limitations](EVIDENCIAS-PENDENTES.md).

## Topology

```mermaid
flowchart LR
    R1["R1 — CE\n172.26.0.1/30"] ---|"Fa0/0.260 ↔ Gi0/0/0/1.260\n802.1Q VLAN 260"| XR1["XR1 — PE\nLo0 1.1.1.1/32"]
    XR1 ---|"Gi0/0/0/0 — primary\n10.0.12.1/30 ↔ 10.0.12.2/30"| XR2["XR2 — PE\nLo0 2.2.2.2/32"]
    XR1 ---|"Gi0/0/0/2 — alternate\n10.0.12.5/30 ↔ 10.0.12.6/30"| XR2
    XR2 ---|"Gi0/0/0/1.260 ↔ Fa0/0.260\n802.1Q VLAN 260"| R2["R2 — CE\n172.26.0.2/30"]
```

Logical diagram derived from configurations, not an EVE-NG screenshot. XR1/XR2 use AS65000 and IS-IS with SR-MPLS. The service carries Ethernet over MPLS; this lab does not use VXLAN/VNI. Devices retain other lab settings, including Layer 3 on the physical CE–PE interfaces. Complete files are not minimal templates.

| Element | XR1 / R1 | XR2 / R2 |
| --- | --- | --- |
| PE loopback | 1.1.1.1/32 | 2.2.2.2/32 |
| PE attachment circuit | Gi0/0/0/1.260, l2transport | Gi0/0/0/1.260, l2transport |
| CE | Fa0/0.260, 172.26.0.1/30 | Fa0/0.260, 172.26.0.2/30 |
| VLAN | 260 | 260 |
| EVPN EVI | 260 | 260 |
| EVPN source / target | 10 / 20 | 20 / 10 |
| Alternate LDP PW | neighbor 2.2.2.2, PW ID 260 | neighbor 1.1.1.1, PW ID 260 |

## Complete collected configurations

- [R1 — running-config](configs/R1-running.cfg)
- [XR1 — running-config](configs/XR1-running.cfg)
- [XR2 — running-config](configs/XR2-running.cfg)
- [R2 — running-config](configs/R2-running.cfg)

All four files represent active **LDP** state at collection time. They are not complete backups of the earlier EVPN stage. Integrity: [SHA256SUMS](SHA256SUMS); metadata: [manifest.json](evidence/manifest.json).

### CEs and attachment circuits

Real running-config excerpts:

```cisco
! R1
interface FastEthernet0/0.260
 encapsulation dot1Q 260
 ip address 172.26.0.1 255.255.255.252
!
! R2
interface FastEthernet0/0.260
 encapsulation dot1Q 260
 ip address 172.26.0.2 255.255.255.252
```

On both PEs:

```cisco
interface GigabitEthernet0/0/0/1.260 l2transport
 encapsulation dot1q 260
 rewrite ingress tag pop 1 symmetric
```

Commit history shows that `rewrite` was added after creation of the EVPN xconnect: XR1 commit 1000000062; XR2 commit 1000000025. Its presence does not prove forwarding.

### EVPN VPWS recovered from real commits

The following excerpts were recovered with `show configuration commit changes`, without rollback. Original evidence: [XR1 history](evidence/XR1-history-cli.txt) and [XR2 history](evidence/XR2-history-cli.txt). These are confirmed historical changes, not a complete historical running-config. Recovered logs show RDs 1.1.1.1:260 and 2.2.2.2:260 and EVPN labels 24016/24010. RT values do not appear in these outputs and are not assumed.

XR1 — BGP in commit 1000000060; xconnect in 1000000061:

```cisco
router bgp 65000
 address-family l2vpn evpn
 !
 neighbor 2.2.2.2
  address-family l2vpn evpn
   route-policy PASS-ALL in
   route-policy PASS-ALL out
  !
 !
!
l2vpn
 xconnect group EVPN-VPWS
  p2p LAB26
   interface GigabitEthernet0/0/0/1.260
   neighbor evpn evi 260 target 20 source 10
```

XR2 — BGP in commit 1000000023; xconnect in 1000000024:

```cisco
router bgp 65000
 address-family l2vpn evpn
 !
 neighbor 1.1.1.1
  address-family l2vpn evpn
   route-policy PASS-ALL in
   route-policy PASS-ALL out
  !
 !
!
l2vpn
 xconnect group EVPN-VPWS
  p2p LAB26
   interface GigabitEthernet0/0/0/1.260
   neighbor evpn evi 260 target 10 source 20
```

The current running-config retains `remote-as 65000`, `update-source Loopback0` and the BGP EVPN family. `PASS-ALL` contains `pass`. Source/target values are reciprocal between PEs. The [historical BGP output](evidence/chat-evpn-control.txt) preserves local and imported Type 1 NLRIs with AC IDs 10 and 20. Three listed prefixes per PE include RD contexts; they do not mean three separate services.

### Alternate test: LDP VPWS

XR1 commit 1000000063 and XR2 commit 1000000026 removed `xconnect group EVPN-VPWS` and added the following group. These excerpts also appear in the current running-configs:

```cisco
! XR1
l2vpn
 pw-class LAB26-LDP
  encapsulation mpls
   protocol ldp
  !
 !
 xconnect group LAB26-LDP
  p2p VLAN260
   interface GigabitEthernet0/0/0/1.260
   neighbor ipv4 2.2.2.2 pw-id 260
    pw-class LAB26-LDP
```

```cisco
! XR2
l2vpn
 pw-class LAB26-LDP
  encapsulation mpls
   protocol ldp
  !
 !
 xconnect group LAB26-LDP
  p2p VLAN260
   interface GigabitEthernet0/0/0/1.260
   neighbor ipv4 1.1.1.1 pw-id 260
    pw-class LAB26-LDP
```

Operational state confirms a targeted LDP session between PE loopbacks. Changing signaling is not the same as changing the backbone's SR-MPLS transport. The user reported the same traffic failure after the switch; no new ping was performed during collection.

## Results and logs

| Check | Result | Evidence type |
| --- | --- | --- |
| BGP EVPN Established, received RT1 and EVPN xconnect UP | Control plane historically validated | [BGP summary](evidence/chat-bgp-summary.txt) and [RT1/xconnect on both PEs](evidence/chat-evpn-control.txt) |
| Ping R1 → R2, 172.26.0.1 → 172.26.0.2 | 0% in historical test | [Original output: 0/5](evidence/chat-ping-r1.txt) |
| ARP with 802.1Q VLAN 260 leaving R1 | Observed during historical troubleshooting | [Three original screenshots](#original-wireshark-screenshots) |
| L2VPN counters in EVPN stage | AC and EVPN packets/bytes = 0 | [XR1 EVPN counters](evidence/chat-evpn-counters.txt) |
| LDP test | Same failure reported | User response, translated: same thing |
| Current LDP xconnect | UP; AC and PW UP on both | Newly collected CLI |
| Current LDP labels | XR1 local 24017/remote 24011; inverse on XR2 | Newly collected CLI |
| LDP AC/PW MTU | 1500; local and remote match | Newly collected CLI |
| LDP AC/PW counters | Received/sent packets and bytes = 0 on both | Newly collected CLI; snapshot, not a delta |
| Current BGP EVPN | Active session, 0 received prefixes; no routes listed | CLI after EVPN xconnect removal |
| Current platform | IOS XRv Series 6.3.1; PID IOSXRV, VID V01 | `show version` and `show inventory` on both PEs |

Complete real logs: [XR1](evidence/XR1-live-cli.txt), [XR2](evidence/XR2-live-cli.txt), [R1](evidence/R1-live-cli.txt), [R2](evidence/R2-live-cli.txt). CE interface supplements: [R1](evidence/R1-history-cli.txt), [R2](evidence/R2-history-cli.txt).

Real XR1 excerpt from the LDP test, 01:56:20 UTC:

```text
Group LAB26-LDP, XC VLAN260, state is up; Interworking none
  AC: GigabitEthernet0/0/0/1.260, state is up
    Statistics:
      packets: received 0, sent 0
      bytes: received 0, sent 0
      drops: illegal VLAN 0, illegal length 0
  PW: neighbor 2.2.2.2, PW ID 260, state is up ( established )
```

Selected excerpt: intervening lines were omitted; the CLI file preserves the full response. On XR1, `show interfaces Gi0/0/0/1.260` lists 78 input packets and zero output packets, while AC/PW counters are zero. This distinguishes subinterface counters from L2VPN counters; it does not independently identify the exact drop point.

Two initially attempted queries were not accepted: `show l2vpn forwarding xconnect detail location 0/0/CPU0` and `show interfaces Ethernet0/0.260` on the CEs. Error responses were preserved. The latter was corrected to `FastEthernet0/0.260` in the supplement. Syntax rejection is not proof that the feature is absent.

## Troubleshooting 0% ping success

1. **Source and destination:** R1 and R2 use 172.26.0.1/30 and 172.26.0.2/30 on VLAN260 subinterfaces. The historical command was `ping 172.26.0.2 source 172.26.0.1`.
2. **Link and tag:** historical evidence records R1 transmitting ARP frames with 802.1Q VLAN260. This demonstrates transmission at the capture point, not delivery to R2. Images are published below. The user corrected the third screenshot's attribution; no image proves reception on XR2–R2.
3. **EVPN control:** BGP session, RT1 and xconnect UP were recorded historically. Signaling UP does not guarantee frames traverse the service.
4. **Forwarding:** missing ARP replies can prevent the CE from sending ICMP to the destination. The user reported no traffic on XR1–XR2 and later confirmed none on XR2–R2. A backbone capture filtered only for ARP/VLAN260 may hide MPLS-encapsulated frames; absence under that filter does not prove absence of MPLS on the wire. No PCAP is available to recheck filters. Zero L2VPN counters reinforce the need to check passage through the AC/PW, but a single snapshot does not demonstrate causality.
5. **LDP isolation test:** keeping VLAN, CEs and backbone unchanged, switching EVPN → LDP did not resolve the reported issue. Collection confirms LDP/AC/PW UP, matching MTUs and zero counters. This weakens an EVPN-signaling-only hypothesis without excluding shared platform, interface or transport problems.
6. **Platform:** version 6.3.1 alone did not identify the family. Collection now provides `cisco IOS XRv Series`, `IOS XRv Chassis`, `PID: IOSXRV` and image `xrvr-os-mbi-6.3.1/mbixrvr-rp.vm` on both. The EVE-NG host template name and disk file have not been inspected.

## Data-plane limitation hypothesis

[Cisco's IOS XRv documentation](https://developer.cisco.com/docs/modeling-labs/ios-xrv/) describes point-to-point L2 MPLS VPN with established control but no forwarding, and distinguishes classic IOS XRv from IOS XRv 9000. The collected identification matches classic IOS XRv; that distinction is no longer based only on version 6.3.1.

**Inference:** the observed behavior is consistent with the documented limitation. The reference describes the image in CML and does not independently certify the exact file used in EVE-NG. This remains the leading hypothesis, not exclusive proof of the cause in this environment. No comparison was performed on a platform with confirmed L2VPN support.

## Completion criterion

**Control plane: validated in historical EVPN evidence and directly in the LDP collection. Data plane: not validated; connectivity failure reported.** This lab must not be presented as end-to-end working EVPN VPWS.

Recovered historical screenshots and logs are published. PCAP/PCAPNG, a complete EVPN-stage running-config and EVE-NG host disk/template identification remain unavailable. Data-plane validation would require ARP requests/replies crossing the service, successful CE–CE pings and correlated counters/captures in both directions on an appropriate platform. That step was not performed in this publication.

## Original Wireshark screenshots

Downloads of real conversation attachments, with no redrawing, additional cropping or image generation. Checksums are in [SHA256SUMS](SHA256SUMS). Numbering follows the conversation; it does not represent three separate capture points.

### 1. ARP transmitted by R1

![R1 ARP requesting 172.26.0.2](images/01-arp-r1.png)

Frames 44 and 48 show “Who has 172.26.0.2? Tell 172.26.0.1”, MAC ca:01:0c:17:00:00, broadcast, 64 bytes. The capture also contains ARP for 10.124.0.x from another service; that traffic does not prove VLAN260 works.

### 2. 802.1Q tag detail

![Original 802.1Q VLAN260 and ARP detail](images/02-dot1q-vlan260.png)

EtherType 0x8100, VLAN ID 260, priority 0, DEI 0 and ARP payload (0x0806), sourced from ca:01:0c:17:00:00. This proves the tag in the captured frame, not traversal of the pseudowire.

### 3. Repeated requests with a VLAN260 filter

![Repeated ARP with arp and vlan.id 260 filter](images/03-arp-filtrado-vlan260.png)

Visible filter: `arp && vlan.id == 260`. Repeated requests go from 172.26.0.1 to 172.26.0.2. After sending this image, the user clarified that the wrong capture had been sent and that no packets appeared in the 0/0/0/0 capture after pinging (translated summary). Thus this screenshot **does not prove arrival at XR2 or R2**. Subsequent statements about missing packets remain reports, not published raw captures.

### Recovered troubleshooting sequence

[Interface and ARP outputs](evidence/chat-access-interfaces.txt) show CE subinterfaces UP, VLAN260 and ARP queries without a destination entry. On XR1 at 01:40:49 UTC, the AC configuration still contained only encapsulation dot1q 260. Commit history confirms subsequent addition of rewrite on both PEs. Detailed xconnect MTU changed from 1504 at 01:40:27 UTC to 1500 at 01:42:35 UTC; counters remained zero. The adjustment did not validate forwarding.

Physical R1–XR1 interfaces were UP with no CRC/input/output errors in the published outputs. Mixed traffic from other services on the link requires correctly filtering and identifying the VLAN under test.
