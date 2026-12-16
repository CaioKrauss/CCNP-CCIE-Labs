# LAB 38 — Carrier Supporting Carrier (CsC)

**Partially validated · 16 December 2026**  
I got 10/10 in both directions on my first test. Then I checked CEF. Both routers were still using the global BGP sessions I’d set up in earlier labs.

Once R1 started sending traffic over VLAN 380 with label 24027, the same ping went from **10/10 to 0/10**. That’s where I started troubleshooting the data plane.

I validated the control plane, but I couldn’t get end-to-end forwarding working over CsC. On XR2, CEF had an adjacency for the next hop, yet the route behind it still showed `unresolved` and `drop`.

[Incident timeline and correction attempts](TROUBLESHOOTING.md) · [Router snapshots](configs/) · [Original CLI](outputs/)

## What changed between the pings

| Source → destination | Selected next hop | Egress | Replies | Interpretation |
| --- | --- | --- | ---: | --- |
| [R1](outputs/R1.txt) → 10.38.2.2 | 10.0.13.2 | Fa0/0, unlabeled | 10/10 | Existing global path, RTT 56/60/64 ms |
| [R2](outputs/R2.txt) → 10.38.1.1 | 10.0.24.1 | Fa0/0, unlabeled | 10/10 | Existing global path, RTT 4/9/12 ms |
| [R1](outputs/R1.txt) → 10.38.2.2 | 10.38.13.2 | Fa0/0.380, label 24027 | 0/10 | CsC path selected, connectivity failed |

I sourced each ping from Loopback38. I only have the R1 result after the path change, so I’m leaving the reverse direction open.

## Topology and addressing

```text
 Customer carrier        Backbone carrier · AS 65000         Customer carrier
 R1 (AS 65101)           XR1                       XR2       R2 (AS 65102)
 CsC-CE ---- VLAN 380 --- CsC-PE ==== SR-MPLS ==== CsC-PE --- VLAN 380 ---- CsC-CE
 Lo38        eBGP-LU     1.1.1.1     iBGP VPNv4   2.2.2.2     eBGP-LU       Lo38
 10.38.1.1/32                                                            10.38.2.2/32
```

I kept the same four routers from [LAB 37](../LAB37-MPLS-L3VPN-SHARED-SERVICES-EXTRANET/README.md) and reused the IS-IS and SR-MPLS backbone. This time I wanted to see how the backbone carrier would transport the customer carrier’s loopbacks using BGP labeled-unicast on the CE–PE links.

I used VLAN 380 on both sides so I could keep the earlier labs running. That also left a second path to each loopback, which turned out to be the first thing I needed to check. I kept the scope to carrier loopback transport. I didn’t build a downstream customer VPN or test customer isolation.

| Device | Platform | VLAN 380 interface | Address | BGP peer on VLAN 380 |
| --- | --- | --- | --- | --- |
| R1 | Cisco 7200, IOS 15.2 | Fa0/0.380 | 10.38.13.1/30 | 10.38.13.2 |
| XR1 | IOS XRv 6.3.1 | Gi0/0/0/1.380 | 10.38.13.2/30 | 10.38.13.1 |
| XR2 | IOS XRv 6.3.1 | Gi0/0/0/1.380 | 10.38.24.1/30 | 10.38.24.2 |
| R2 | Cisco 7200, IOS 15.2 | Fa0/0.380 | 10.38.24.2/30 | 10.38.24.1 |

## How I built the lab

1. On R1 and R2, I configured Loopback38 and the VLAN 380 subinterfaces. I enabled MPLS BGP forwarding, advertised each local /32 and configured `send-label` toward the PE.
2. On both PEs, I created `LAB38-CSC`, assigned the tagged interfaces to it and used RT 65000:380 for import and export. I used RD 65000:381 on XR1 and 65000:382 on XR2.
3. I configured `allocate-label all` under IPv4 unicast in the VRF. Under each CE neighbor, I enabled IPv4 labeled-unicast and applied `PASS-ALL` in both directions.
4. I followed each /32 through BGP, the VRF routing table and the MPLS forwarding table. On the CEs, I checked which next hop CEF actually selected.
5. I set weight 500 on both CsC neighbors to prefer those paths without taking down the global sessions. I documented the [changes and retests](TROUBLESHOOTING.md) in the order I worked through them.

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

I saved the CLI from my original tests in “Histórico de chats” in the CCNP/CCIE project. Each section includes the source message ID. The XR timestamps run from 06:06:48 to 06:15:49 UTC on 16 December 2026. The IOS excerpts have no timestamps. I kept the incomplete prompts and commands that returned no entries. I masked credentials, operator names, management addresses and ARP MACs.

I’m keeping the test outputs separate from the running configs. The backups came from EVE-NG on **16 December 2026**, a few minutes after the last test. With `terminal length 0`, two consecutive reads matched on each router. The checks covered the header, hostname, final `end` and EXEC prompt. These files include the earlier labs too. The collection didn’t change any configuration, compare startup-config or rerun the pings.

## Original proposed configuration

Below is the configuration I started with, before the weight change. I’ve kept the original proposals here so I can compare them with the actual running configs linked above. The snapshots confirm the resulting settings. I don’t have a transcript of every commit.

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
