# LAB 36 — Selective VRF Import/Export Policies (6VPE)

On 8 December 2026, I used the 6VPE setup from LAB 33 to test a change on just one prefix. I wanted XR1 to import `2001:db8:320:2::/64` into a separate VRF while keeping the transit /64 out. Both routes already carried RT 65000:320, so I added a second RT on XR2 and checked the two routes side by side.

I kept both IOS XRv 6.3.1 PEs in AS 65000 and used the existing interfaces. Device times below are UTC.

## Goal and difference from LAB 35

In LAB 35 I checked which RT interests the PEs exchanged. Here I changed the RTs attached to individual VPNv6 routes and checked what made it into the test VRF. The two tests answer different questions.

## Topology and preserved service

```text
R1 (CE) ── XR1 (PE; 1.1.1.1) === SR-MPLS === XR2 (PE; 2.2.2.2) ── R2 (CE)
                   AS 65000: MP-BGP VPNv6
   Existing VPNv6: LAB32-6VPE, RT import/export 65000:320
   New test VRF: XR1 LAB35-IMPORT-TEST, RD 65000:350, import RT 65000:350
```

The existing CE–PE VLAN 320 connectivity and routing were not modified by this exercise. The original 6VPE service imports RT `65000:320` on both PEs. XR2 exports routes with RD `65000:322`.

## Sequence of implementation

1. My first attempt to attach `LAB35-EXPORT-RT` to XR2's `LAB32-6VPE` was **rejected**: `Policy [LAB35-EXPORT-RT] must be defined before it can be attached`. This was a policy-order error, not a demonstrated XRv incompatibility.
2. I defined `route-policy LAB35-EXPORT-RT\n pass\nend-policy` and attached it to `vrf LAB32-6VPE / address-family ipv6 unicast / export route-policy LAB35-EXPORT-RT`; commit succeeded. Confirmed `import route-target 65000:320` and `export route-target 65000:320` unchanged, VPNv6 peer Established with **2 received** prefixes.
3. The baseline XR2 VPNv6 table displayed 6 total displayed paths (including locally imported VRF views), with prefixes `2001:DB8:320:2::/64` and `2001:DB8:2432::/64` locally originated. R2→R1 ping **5/5**, RTT **44/48/52 ms**.
4. I created `prefix-set LAB35-PFX-EXPORT` matching only `2001:DB8:320:2::/64`, and `LAB35-EXPORT-SELECTIVE` with `set extcommunity rt (65000:350) additive` inside the match, followed by `pass`. Both are directly confirmed by original `show running-config` outputs.
5. I changed XR2's VRF export policy to `LAB35-EXPORT-SELECTIVE`. Detailed BGP outputs on XR2 confirmed RTs **320+350** for the selected /64 and only **320** for `2001:DB8:2432::/64`. XR1 independently received the same attributes, with received service label **24010**. Both were advertised by XR2.
6. On XR1, I created `vrf LAB35-IMPORT-TEST`, AF IPv6 with `import route-target 65000:350`; BGP VRF `rd 65000:350` and `label mode per-vrf`. The VPNv6 table contained **one imported prefix** under RD 65000:350, and `show route vrf LAB35-IMPORT-TEST ipv6` installed only `B 2001:db8:320:2::/64 [200/0] via ::ffff:2.2.2.2`. The other locally originated XR2 transit /64 did **not** appear in the test VRF.

## Prefix/RT verification

| XR2 VPNv6 prefix | On XR2 | Received on XR1 | Imported in XR1 LAB35-IMPORT-TEST |
| --- | --- | --- | --- |
| `2001:db8:320:2::/64` | `RT:65000:320 RT:65000:350` | Same RTs, received label 24010 | **Yes** (BGP AD 200) |
| `2001:db8:2432::/64` | `RT:65000:320` | Same RT, received label 24010 | **No** |

**Labels:** XR2 showed `Local Label: 24010 (with rewrite)` for both prefixes; XR1 showed `Received Label 24010`. A shared service label is consistent with the existing per-VRF label mode. This is BGP control-plane evidence, not a packet capture of MPLS labels on the wire.

## My CLI and configuration notes

- [My original CLI, ordered evidence](outputs/CLI-OBSERVED.md) — failed commit, successful association, route-policy and prefix-set, before/after VPNv6 routes, R2 ping, XR2/XR1 BGP attributes and final VRF import.
- [Final incremental configuration inferred/partly shown](configs/FINAL-INCREMENTAL-CONFIG.md) — labels each portion as directly observed or inferred from successful operational results.
- [Earlier XR1/XR2/R2 sanitized full configs](../../06-BGP-Advanced/LAB34-BGP-RTC/configs/current-2026-12-08/) — captured at ~03:48 America/Sao_Paulo **before** the final LAB 36 selective configuration. I kept those files as a record of the earlier state.

## Validation boundary

I verified the added RT on XR2, the received attributes on XR1 and the single imported route in the IPv6 RIB. My R2 → R1 ping passed before the final policy change. I don’t have a second CE test after the import.

The part I could verify was route selection. I didn’t attach a CE to the test VRF, test packet forwarding through it or measure RTC suppression. I’ve linked the later shared snapshot separately below.

## What I backed up on 8 December 2026

I collected [R1, XR1, XR2 and R2](../../snapshots/2026-12-08_041358-0300/README.md) through the EVE-NG consoles at **04:13:58–04:14:08 in São Paulo (07:13:58–07:14:08 UTC)**. I use this same snapshot for LABs 35–37. It shows the shared environment after the tests, so I use the original CLI to check what happened during each lab.

With `terminal length 0`, two reads matched on each router. I checked the hostname, header, final `end` and EXEC prompt and masked credentials before publication. The collection was read-only. I didn’t check startup persistence or repeat the tests.
