# LAB 37 — OSPF PE–CE, Domain-ID, DN Bit over MPLS L3VPN

I changed the OSPF Domain-ID on XR2 and watched the same prefix on R2 go from **O IA to O E2**. When I restored the original value, it came back as **O IA**. I followed the route through VPNv4 and the OSPF database to see what changed in the LSAs.

I ran this on 8 December 2026 with Cisco 7200s at the edges and IOS XRv 6.3.1 on the PEs. Device times are UTC.

## Fixed topology

```text
R1 [IOS CE] -- VLAN360 -- XR1 [IOS XR PE, Lo0 1.1.1.1]
                                  ||
                          IS-IS / SR-MPLS
                                  ||
R2 [IOS CE] -- VLAN360 -- XR2 [IOS XR PE, Lo0 2.2.2.2]

R1: Fa0/0.360 10.36.13.1/30, Lo36 10.36.1.1/32
XR1: Gi0/0/0/1.360 10.36.13.2/30, OSPF LAB36 RID 1.1.1.36
XR2: Gi0/0/0/1.360 10.36.24.1/30, OSPF LAB36 RID 2.2.2.36
R2: Fa0/0.360 10.36.24.2/30, Lo36 10.36.2.2/32
OSPF area 0; PE VRF LAB36-OSPF; BGP AS65000; VPNv4 RT65000:360
XR1 VPNv4 RD65000:361; XR2 VPNv4 RD65000:362
```

I reused the four routers and kept LAB36-OSPF separate from the 6VPE and selective import setup. I left the existing RTC configuration in place.

## Test sequence and evidence

| Phase | Original observation | Interpretation |
| --- | --- | --- |
| Domain-ID input validation | XR1 commit rejected `domain-id type 0105 value 1AF236`: *Domain id value size is wrong* | Corrected to 6-byte value `0000001AF236`; do not present the bad command as a valid configuration |
| Network type mismatch | XR1 log: `NETWORK_TYPE_MISMATCH`, unexpected non-zero DR `10.36.13.1` | R1 default broadcast was incompatible with XR1 point-to-point; CE interface changed to `ip ospf network point-to-point` |
| OSPF adjacency XR1–R1 | XR1 neighbor `3.3.3.36 FULL/-`; R1 neighbor `1.1.1.36 FULL/-`; both P2P, area 0, 10/40 timers | PE–CE control plane working |
| OSPF adjacency XR2–R2 | XR2 neighbor `4.4.4.36 FULL/-`; R2 neighbor `2.2.2.36 FULL/-` | Other PE–CE control plane working |
| Matching Domain-ID | XR2 BGP VPNv4 `10.36.1.1/32`: domain-id `0x105:0x0000001af236`, OSPF route-type `0:1:0x0`, OSPF RID `1.1.1.36`, RT65000:360, received label `24019` | OSPF attributes carried in VPNv4 and label received |
| Matching Domain-ID LSDB | XR2 and R2: Type-3 summary LSA `10.36.1.1/32` advertised by `2.2.2.36`, metric 2, `DN`/`Downward` bit present | Interarea LSA reconstructed and DN-marked |
| Matching Domain-ID CE routing | R2: `O IA 10.36.1.1/32 [110/3]` via `10.36.24.1`; R1: `10.36.2.2/32` OSPF interarea metric 3 | Both CEs learned remote site routes |
| CE traffic | R1→R2 `10/10`, RTT `48/60/100 ms`; R2→R1 `10/10`, RTT `52/62/84 ms` | Bidirectional forwarding validated before Domain-ID mismatch experiment |
| XR2 Domain-ID changed | XR2 `0000001AF237` only; R2 prefix `10.36.1.1/32` became OSPF external type 2, metric 2; Type-5 LSA with Downward bit and tag `3489725928` | Demonstrated nonmatching-domain reorigination to external route; previous Type-3 at MAXAGE |
| Restore original Domain-ID | XR2 restored to `0000001AF236`; R2 route returned to `O IA [110/3]`, Type-3 with Downward; Type-5 query no longer contained target; R2→R1 ping `10/10`, RTT `48/61/92 ms` | Original interarea behavior and reachability restored |

## OSPF / VPNv4 controls

- The XR1 locally originated `10.36.1.1/32` VPNv4 route carried `Local Label 24019 (with rewrite)` and was advertised to XR2, where label `24019` was received.
- XR2 advertised OSPF summary LSAs with DN bit set: `Options: (No TOS-capability, DC, DN)`; R2 interpreted this as `Downward`. The bit is used to prevent unwanted reintroduction by PEs; this experiment **did not** create a second PE-to-CE loop or demonstrate actual suppression.
- When the Domain-IDs differed, XR2 originated external Type-5 `10.36.1.1` and `10.36.13.0`, tagged `3489725928`. In the R2 output the old Type-3 was `MAXAGE(3605)` and marked for deletion. The test directly shows withdrawal/reorigination and restoration.
- The route metric changed from interarea 3 to external type-2 metric 2. Compare OSPF *route types* rather than the numeric metric alone.

## My CLI and configuration notes

- [My original CLI excerpts](outputs/CLI-USER-EXCERPTS.md) — original command text, date/time, and selected supporting output lines (omitted lines explicitly indicated), covering both failures and successes.
- [Incremental configuration and fixes](configs/INCREMENTAL-CONFIG.md) — proposed commands and changes that were verified through operational state, clearly separated from full collected running-configs.
- I kept the [LAB 35 backups](../../06-BGP-Advanced/LAB34-BGP-RTC/configs/current-2026-12-08/) separate because they predate this experiment.
- I didn’t capture every router’s full LSDB in both states, take a packet capture or deliberately create a loop.

## What I checked after restoring the Domain-ID

I checked the rollback on R2. The route was back to O IA, the database showed a Type 3 again and the ping returned 10/10. I didn’t check startup persistence. I collected the full running configs later.

## What I backed up on 8 December 2026

I collected [R1, XR1, XR2 and R2](../../snapshots/2026-12-08_041358-0300/README.md) through the EVE-NG consoles at **04:13:58–04:14:08 in São Paulo (07:13:58–07:14:08 UTC)**. I use this same snapshot for LABs 35–37. It shows the shared environment after the tests, so I use the original CLI to check what happened during each lab.

With `terminal length 0`, two reads matched on each router. I checked the hostname, header, final `end` and EXEC prompt and masked credentials before publication. The collection was read-only. I didn’t check startup persistence or repeat the tests.
