# LAB 38 — Carrier Supporting Carrier (CsC)

**Partially validated · 16 December 2026**  
The control plane exchanged labeled routes. End-to-end forwarding failed. R1 selected label 24027 on VLAN 380 and received **0/10** replies. XR2 installed the destination in its VRF routing table but could not resolve the recursive CEF entry. The root cause remains open.

[Incident timeline and correction attempts](TROUBLESHOOTING.md) · [Router snapshots](configs/) · [Original CLI](outputs/)

## What the tests establish

| Source → destination | Selected next hop | Egress | Replies | Interpretation |
| --- | --- | --- | ---: | --- |
| [R1](outputs/R1.txt) → 10.38.2.2 | 10.0.13.2 | Fa0/0, unlabeled | 10/10 | Existing global path, RTT 56/60/64 ms |
| [R2](outputs/R2.txt) → 10.38.1.1 | 10.0.24.1 | Fa0/0, unlabeled | 10/10 | Existing global path, RTT 4/9/12 ms |
| [R1](outputs/R1.txt) → 10.38.2.2 | 10.38.13.2 | Fa0/0.380, label 24027 | 0/10 | CsC path selected, connectivity failed |

The source was Loopback38 in each test. The record contains no reverse ping after the path change. The two successful baseline tests cannot establish CsC connectivity.

## Topology and addressing

```text
 Customer carrier        Backbone carrier · AS 65000         Customer carrier
 R1 (AS 65101)           XR1                       XR2       R2 (AS 65102)
 CsC-CE ---- VLAN 380 --- CsC-PE ==== SR-MPLS ==== CsC-PE --- VLAN 380 ---- CsC-CE
 Lo38        eBGP-LU     1.1.1.1     iBGP VPNv4   2.2.2.2     eBGP-LU       Lo38
 10.38.1.1/32                                                            10.38.2.2/32
```

The four-node EVE-NG lab uses the existing IS-IS and SR-MPLS core. Each customer edge represents one site. The experiment covers carrier loopback transport, with no downstream customer VPN or isolation test. Existing global peers remain active and provide competing routes.

| Device | Platform | VLAN 380 interface | Address | BGP peer on VLAN 380 |
| --- | --- | --- | --- | --- |
| R1 | Cisco 7200, IOS 15.2 | Fa0/0.380 | 10.38.13.1/30 | 10.38.13.2 |
| XR1 | IOS XRv 6.3.1 | Gi0/0/0/1.380 | 10.38.13.2/30 | 10.38.13.1 |
| XR2 | IOS XRv 6.3.1 | Gi0/0/0/1.380 | 10.38.24.1/30 | 10.38.24.2 |
| R2 | Cisco 7200, IOS 15.2 | Fa0/0.380 | 10.38.24.2/30 | 10.38.24.1 |

## Implementation and verification

1. Create Loopback38 and the tagged CE links. Enable MPLS BGP forwarding, advertise the local /32 and activate label exchange with the PE.
2. Create LAB38-CSC on each PE. Import and export RT 65000:380. Use RD 65000:381 on XR1 and 65000:382 on XR2. Bind each tagged interface to the VRF.
3. Allocate labels under the VRF IPv4 unicast family. Configure IPv4 labeled-unicast under each CE neighbor with the existing PASS-ALL policy in both directions.
4. Compare the VRF BGP table and RIB with the LFIB. On each CE, compare BGP label candidates with the route actually selected in CEF before interpreting pings.
5. Prefer the CsC peer using local weight 500. Both CE snapshots confirm the setting. Only R1 has a recorded post-change CEF and ping. See the [diagnostic sequence](TROUBLESHOOTING.md) for the exact commands and temporary experiments.

### Control-plane evidence

| Prefix | XR1 VRF next hop | XR2 VRF next hop | Label operations in the recorded LFIBs |
| --- | --- | --- | --- |
| 10.38.1.1/32 | 10.38.13.1, eBGP | 1.1.1.1, iBGP | XR2 24020 → 24029, XR1 pop toward R1 |
| 10.38.2.2/32 | 2.2.2.2, iBGP | 10.38.24.2, eBGP | XR1 24027 → 24018, XR2 pop toward R2 |

[XR1](outputs/XR1.txt) and [XR2](outputs/XR2.txt) show local routes at distance 20 and remote routes at 200. The remote paths, RD-qualified LFIB entries and configured VPNv4 peers support VPN route exchange. The record contains no dedicated full VPNv4 dump for LAB 38. XR2's explicit LU summary shows two received prefixes. The VRF also carries 198.51.100.0/24 from the shared environment. Label numbers are local observations and may change.

## Evidence inventory

| Router | Sanitized running configuration | Lines | Collection time, São Paulo (UTC−03:00) | Original session |
| --- | --- | ---: | --- | --- |
| R1 | [R1.cfg](configs/R1.cfg) | 200 | 03:18:54–03:18:58 | [R1.txt](outputs/R1.txt) |
| R2 | [R2.cfg](configs/R2.cfg) | 176 | 03:18:58–03:19:01 | [R2.txt](outputs/R2.txt) |
| XR1 | [XR1.cfg](configs/XR1.cfg) | 530 | 03:18:51–03:18:53 | [XR1.txt](outputs/XR1.txt) |
| XR2 | [XR2.cfg](configs/XR2.cfg) | 385 | 03:18:53–03:18:54 | [XR2.txt](outputs/XR2.txt) |

The operational evidence comes from the CCNP/CCIE project conversation “Histórico de chats”. Section headers identify source messages. XR timestamps span 06:06:48–06:15:49 UTC on 16 December 2026. IOS excerpts have no device timestamps. Prompt fragments and empty command results are retained. Credentials, operator names, management addressing and ARP MACs are masked where applicable.

The later snapshots were collected on **16 December 2026** using EVE-NG consoles with pagination disabled (`terminal length 0`). Two consecutive configuration bodies matched per router. Header, hostname, final `end` and prompt were checked. The files include prior lab features and show running state at collection only. No startup comparison, configuration change or new ping was performed during collection.

## Original proposed configuration

These incremental blocks reproduce the design from the conversation. The four linked snapshots independently verify the resulting interface, VRF and BGP settings. Configuration mode commands below document the proposal. They are not a commit transcript or a procedure for replacing the shared environment.

<details>
<summary>R1 · initial proposal</summary>

```cisco
configure terminal

interface Loopback38
 ip address 10.38.1.1 255.255.255.255
!
interface FastEthernet0/0.380
 encapsulation dot1Q 380
 ip address 10.38.13.1 255.255.255.252
 mpls bgp forwarding
!
router bgp 65101
 neighbor 10.38.13.2 remote-as 65000
 address-family ipv4
  network 10.38.1.1 mask 255.255.255.255
  neighbor 10.38.13.2 activate
  neighbor 10.38.13.2 send-label
 exit-address-family
!
end
```

</details>

<details>
<summary>XR1 · initial proposal</summary>

```cisco
configure

vrf LAB38-CSC
 address-family ipv4 unicast
  import route-target
   65000:380
  !
  export route-target
   65000:380
  !
 !
!
interface GigabitEthernet0/0/0/1.380
 encapsulation dot1q 380
 vrf LAB38-CSC
 ipv4 address 10.38.13.2 255.255.255.252
!
router bgp 65000
 vrf LAB38-CSC
  rd 65000:381
  address-family ipv4 unicast
   allocate-label all
  !
  neighbor 10.38.13.1
   remote-as 65101
   address-family ipv4 labeled-unicast
    route-policy PASS-ALL in
    route-policy PASS-ALL out
   !
  !
 !
!
commit
```

</details>

<details>
<summary>XR2 · initial proposal</summary>

```cisco
configure

vrf LAB38-CSC
 address-family ipv4 unicast
  import route-target
   65000:380
  !
  export route-target
   65000:380
  !
 !
!
interface GigabitEthernet0/0/0/1.380
 encapsulation dot1q 380
 vrf LAB38-CSC
 ipv4 address 10.38.24.1 255.255.255.252
!
router bgp 65000
 vrf LAB38-CSC
  rd 65000:382
  address-family ipv4 unicast
   allocate-label all
  !
  neighbor 10.38.24.2
   remote-as 65102
   address-family ipv4 labeled-unicast
    route-policy PASS-ALL in
    route-policy PASS-ALL out
   !
  !
 !
!
commit
```

</details>

<details>
<summary>R2 · initial proposal</summary>

```cisco
configure terminal

interface Loopback38
 ip address 10.38.2.2 255.255.255.255
!
interface FastEthernet0/0.380
 encapsulation dot1Q 380
 ip address 10.38.24.2 255.255.255.252
 mpls bgp forwarding
!
router bgp 65102
 neighbor 10.38.24.1 remote-as 65000
 address-family ipv4
  network 10.38.2.2 mask 255.255.255.255
  neighbor 10.38.24.1 activate
  neighbor 10.38.24.1 send-label
 exit-address-family
!
end
```

</details>
