# LAB 08 — VPLS Bridge with a VPWS Spoke

After connecting two CEs with VPWS, I added a bridge domain on the CSR1000v. Three CEs were local and CE1 was behind the Cisco 7200 pseudowire. I wanted to see exactly where R1 learned each MAC before testing all 12 directions in `192.168.100.0/24`.

## My topology

```text
CE2 (.2) -- Gi3
CE3 (.3) -- Gi2  R1 CSR1000v (BD 100 + VFI VPLS100)
CE4 (.4) -- Gi1       |
                        Gi4 -- MPLS/LDP -- R2 Cisco 7200 -- CE1 (.1)
                             PW VC 100
```

R1 connects three local Ethernet service instances and one VFI to **bridge-domain 100**. R2 uses a **point-to-point xconnect**, not a multipoint VFI. The R1–R2 underlay has static loopback routes; I did **not** use LAB 07's IS-IS transit core.

## What I configured

```cisco
! R1 CSR1000v:
l2vpn vfi context VPLS100
 vpn id 100
 member 2.2.2.2 encapsulation mpls
!
bridge-domain 100
 member GigabitEthernet1 service-instance 100
 member GigabitEthernet2 service-instance 100
 member GigabitEthernet3 service-instance 100
 member vfi VPLS100
!
! R2 Cisco 7200, CE-facing:
interface FastEthernet0/0
 xconnect 1.1.1.1 100 encapsulation mpls
```

## What I observed (2026-11-14)

- Bridge-domain **UP**, VFI/PW **UP** and LDP **Oper**.
- R1 learned CE1's MAC via the remote PW and CE2/CE3/CE4 on their local EFPs.
- **All 12 directed CE pairs reached 10/10 replies.** Three pairs first returned 9/10 and succeeded on a repeat; I did not capture the reason.
- R2 PW counters increased: receive **49 → 112**, send **122 → 191**; no observed drops.
- Running/startup service configurations matched on all six nodes; CSR1000v certificates used different storage representations.

## Why I tested 12 directions

The MAC table told me which way each frame should leave R1. I then tested every CE as both sender and receiver. That’s why I recorded 12 directions for four CEs.

```cisco
! R1:
show bridge-domain 100
show l2vpn vfi
show mpls ldp neighbor
! R2:
show mpls l2transport vc detail
! CEs:
show ip arp
ping 192.168.100.1 repeat 10
```

**Limit:** one PW does **not** test VPLS mesh split-horizon, flooding rules, MTU extremes, failure recovery or performance. R2/CEs showed a pending configuration-register change, not tested by a reboot.

**Evidence:** [Running configs](configs/LAB07-VPLS-2026-11-14/) · [Console and startup evidence](evidencias/LAB07-VPLS-2026-11-14/) · [Collector manifest](evidencias/LAB07-VPLS-2026-11-14/manifest.json).
