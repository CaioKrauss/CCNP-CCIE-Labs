# LAB 35 — Selective VRF Import/Export Policies (6VPE)

**Date:** 2026-12-08 (device timestamps UTC). **Platform:** XR1/XR2 Cisco IOS XRv 6.3.1, AS 65000. **Result:** selective VPNv6 RT assignment at XR2 **and** selective import into an isolated XR1 test VRF validated with original user CLI. No additional router or interface was added.

## Goal and difference from LAB 34

LAB 34 RTC controls which RT interests a BGP speaker advertises and, in principle, which VPN updates it distributes. LAB 35 controls **which RT extended communities are attached to specific VPNv6 prefixes**, and which VPN routes are imported into a VRF. This lab tests RT export/import behavior, **not selective RTC update suppression**.

## Topology and preserved service

```text
R1 (CE) ── XR1 (PE; 1.1.1.1) === SR-MPLS === XR2 (PE; 2.2.2.2) ── R2 (CE)
                   AS 65000: MP-BGP VPNv6
   Existing VPNv6: LAB32-6VPE, RT import/export 65000:320
   New test VRF: XR1 LAB35-IMPORT-TEST, RD 65000:350, import RT 65000:350
```

The existing CE–PE VLAN 320 connectivity and routing were not modified by this exercise. The original 6VPE service imports RT `65000:320` on both PEs. XR2 exports routes with RD `65000:322`.

## Sequence of implementation

1. The first attempt to attach `LAB35-EXPORT-RT` to XR2's `LAB32-6VPE` was **rejected**: `Policy [LAB35-EXPORT-RT] must be defined before it can be attached`. This was a policy-order error, not a demonstrated XRv incompatibility.
2. Defined `route-policy LAB35-EXPORT-RT\n pass\nend-policy` and attached it to `vrf LAB32-6VPE / address-family ipv6 unicast / export route-policy LAB35-EXPORT-RT`; commit succeeded. Confirmed `import route-target 65000:320` and `export route-target 65000:320` unchanged, VPNv6 peer Established with **2 received** prefixes.
3. Baseline XR2 VPNv6 table displayed 6 total displayed paths (including locally imported VRF views), with prefixes `2001:DB8:320:2::/64` and `2001:DB8:2432::/64` locally originated. R2→R1 ping **5/5**, RTT **44/48/52 ms**.
4. Created `prefix-set LAB35-PFX-EXPORT` matching only `2001:DB8:320:2::/64`, and `LAB35-EXPORT-SELECTIVE` with `set extcommunity rt (65000:350) additive` inside the match, followed by `pass`. Both are directly confirmed by original `show running-config` outputs.
5. Changed XR2's VRF export policy to `LAB35-EXPORT-SELECTIVE`. Detailed BGP outputs on XR2 confirmed RTs **320+350** for the selected /64 and only **320** for `2001:DB8:2432::/64`. XR1 independently received the same attributes, with received service label **24010**. Both were advertised by XR2.
6. On XR1, created `vrf LAB35-IMPORT-TEST`, AF IPv6 with `import route-target 65000:350`; BGP VRF `rd 65000:350` and `label mode per-vrf`. The VPNv6 table contained **one imported prefix** under RD 65000:350, and `show route vrf LAB35-IMPORT-TEST ipv6` installed only `B 2001:db8:320:2::/64 [200/0] via ::ffff:2.2.2.2`. The other locally originated XR2 transit /64 did **not** appear in the test VRF.

## Prefix/RT verification

| XR2 VPNv6 prefix | On XR2 | Received on XR1 | Imported in XR1 LAB35-IMPORT-TEST |
| --- | --- | --- | --- |
| `2001:db8:320:2::/64` | `RT:65000:320 RT:65000:350` | Same RTs, received label 24010 | **Yes** (BGP AD 200) |
| `2001:db8:2432::/64` | `RT:65000:320` | Same RT, received label 24010 | **No** |

**Labels:** XR2 showed `Local Label: 24010 (with rewrite)` for both prefixes; XR1 showed `Received Label 24010`. A shared service label is consistent with the existing per-VRF label mode. This is BGP control-plane evidence, not a packet capture of MPLS labels on the wire.

## Original evidence and configuration provenance

- [User-pasted CLI, ordered evidence](outputs/CLI-OBSERVED.md) — failed commit, successful association, route-policy and prefix-set, before/after VPNv6 routes, R2 ping, XR2/XR1 BGP attributes and final VRF import.
- [Final incremental configuration inferred/partly shown](configs/FINAL-INCREMENTAL-CONFIG.md) — labels each portion as directly observed or inferred from successful operational results.
- [Earlier XR1/XR2/R2 sanitized full configs](../../06-BGP-Advanced/LAB34-BGP-RTC/configs/current-2026-12-08/) — captured at ~03:48 America/Sao_Paulo **before** the final LAB35 selective configuration. They **must not** be labeled LAB35 final backups. XR1/R1 full final running-config and XR2 final full running-config were not collected in this chat.

## Validation boundary

**Completed:** prefix-selective additive export at XR2; VPNv6 propagation of modified RT communities to XR1; RT-specific import and IPv6 RIB installation into XR1 test VRF. **Preservation of existing data plane:** R2→R1 passed before final selectivity changes; a new bidirectional CE ping **after the final import test** was not provided. No forwarding test from inside the test VRF was run; it has no CE interface.

This lab does not claim packet-level validation of new test VRF forwarding, selective RTC suppression, new per-lab full router backups, or a fresh live console collection as part of the original lab evidence. The separately dated collection below now supplies current full running-configs. The standalone lab can be considered **complete for its import/export policy objective**. Backup/persistence coverage is separate.

## Current shared-environment snapshot — 2026-12-08

[Complete sanitized running-configs for R1, XR1, XR2 and R2](../../snapshots/2026-12-08_041358-0300/README.md) were collected live via EVE-NG Telnet on **2026-12-08, 04:13:58–04:14:08 America/Sao_Paulo (07:13:58–07:14:08 UTC)**. This is one shared snapshot referenced by LABs 34, 35 and 36, not the exact historical end state of any individual lab. Earlier snapshots and original CLI evidence are preserved.

Each device was collected with `terminal length 0`; hostname, configuration header, final `end`, expected EXEC prompt and two identical consecutive captures were checked. Secrets were sanitized before publication. No configuration, commit, save or reload was performed on the routers. This records running state only; startup persistence and operational tests were not revalidated.
