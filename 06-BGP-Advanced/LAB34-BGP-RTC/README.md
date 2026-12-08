# LAB 34 — BGP Route Target Constraint (RTC)

## Result and evidence boundary

RTC signaling between XR1 and XR2 was validated, and the existing 6VPE service passed bidirectional IPv6 tests. **Selective suppression of a VPN route carrying an unrequested RT was not tested.** No reduction in update volume or memory consumption was measured.

The primary source is the user's CLI in the chat **Análise BGP LU**, including its original `Texto colado.txt` attachment. Historical device timestamps are December 8, 2026, around 06:26–06:28 UTC. The configuration snapshot collected at approximately 03:48 São Paulo time is later and already contains LAB35 changes. It is not a reconstruction of the exact LAB34 end state.

## Topology

```text
R1 (CE) -------- XR1 (PE) ===== SR-MPLS ===== XR2 (PE) -------- R2 (CE)
                 1.1.1.1                   2.2.2.2
                 +---------- AS65000 -----------+
                          iBGP IPv4 RT-Filter

6VPE service: LAB32-6VPE, RT 65000:320
R1 test address: 2001:db8:320:1::1
R2 test address: 2001:db8:320:2::2
```

The PEs use IOS XRv 6.3.1. This RTC exchange is between the two existing PEs; no dedicated route reflector was added for the experiment. Other address families and previous lab configurations remain present in the shared environment.

## What RTC changes

RTC exchanges RT membership information through MP-BGP. A speaker can use that information to restrict VPN route advertisements to interested peers. Import RT configuration still determines which VPN routes a VRF imports; RTC constrains distribution between BGP speakers. See [RFC 4684](https://www.rfc-editor.org/rfc/rfc4684), sections 3–6.

In this experiment both PEs originate the same three interests. That validates membership exchange but does not demonstrate the behavior of a peer lacking a matching interest. The displayed `65000:2:65000:320/96` is an RTC NLRI, not a customer IPv4 /96 route.

## Configuration

The incremental configuration below was proposed in the source chat, is consistent with the historical neighbor outputs, and is present in the later running-configs. It is **reconstructed configuration**, not a historical pasted commit transcript or a full show run.

XR1:

```cisco
router bgp 65000
 address-family ipv4 rt-filter
 !
 neighbor 2.2.2.2
  address-family ipv4 rt-filter
   route-policy PASS-ALL in
   route-policy PASS-ALL out
```

XR2:

```cisco
router bgp 65000
 address-family ipv4 rt-filter
 !
 neighbor 1.1.1.1
  address-family ipv4 rt-filter
   route-policy PASS-ALL in
   route-policy PASS-ALL out
```

The global AF enables RTC in the BGP instance; the neighbor AF activates the exchange for the peer. The existing PASS-ALL policy permits the membership routes in both directions. Existing remote-as, loopback update-source, transport and VPN address families are prerequisites, not replaced by these snippets. No RTC configuration was required on the CEs. See [configuration provenance](configs/README.md).

## Observed sequence

| Stage | Direct evidence | Interpretation |
|---|---|---|
| Initial XR1, 06:26:43 UTC | Session age 7 seconds; 0 received; three local entries marked `*`; advertised/received route listings empty | Insufficient evidence of exchanged membership at that instant |
| Initial XR2, 06:26:54 UTC | Session age 17 seconds; same three local entries; 0 received | Preserve this transient observation instead of reporting immediate success |
| XR1, 06:27:42 UTC | RT320 has two paths, local best and internal remote path; advertised to XR2 | Membership originated, received and advertised |
| XR2, 06:27:57 UTC | Equivalent RT320 paths; advertised to XR1 | Reciprocal membership exchange |
| Neighbor details on both PEs | RT Constraint advertised and received; 3 accepted; 3 advertised; RTC enabled for VPN updates | Negotiated RTC and exchanged interests |
| VPNv6 on both PEs | 2 accepted prefixes, 2 best paths; 4 advertised | VPNv6 exchange remained active |
| R1 → R2 | 5/5, RTT 40/46/56 ms | IPv6 service reachability preserved in this test |
| R2 → R1 | 5/5, RTT 28/44/56 ms | Reverse service reachability preserved |

The three observed interests are RTs **65000:100, 65000:124 and 65000:320**. The later detailed outputs resolve the initial uncertainty. No intervening corrective configuration is present in the recovered LAB34 messages; the exact timer or internal cause of the transient state was not established.

The neighbor counter `0 are bestpaths` applies to the three received RTC paths. Each PE also originates the same interests and prefers its local paths; the detailed RT320 output shows local weight 32768 and the remote valid internal path. It is not evidence of failed RTC exchange.

## Original CLI evidence

- [Initial RTC outputs from both PEs](outputs/01-initial-rtc.txt) — user message `62c83a24-8b0b-4954-85cb-0b09cce00457`.
- [XR1 detailed RTC and neighbor output](outputs/02-xr1-converged.txt) — original `Texto colado.txt`, attached to the following message.
- [XR2 detailed RTC and neighbor output](outputs/03-xr2-converged.txt) — user message `bef7eef3-bb8e-41e2-919d-9e757f91938d`.
- [Bidirectional IPv6 pings](outputs/04-ipv6-pings.txt) — user message `e526361c-60e4-4461-9899-e30e2839ffb4`.

The LAB34 attachment is text. No screenshot or packet capture was identified as belonging to LAB34; images from older labs are not reused as RTC evidence. Outputs retain their original command syntax and values, with sensitive authentication values redacted if present.

## Verification commands and how to read them

On XR1 (substitute 1.1.1.1 on XR2):

```cisco
show bgp ipv4 rt-filter summary
show bgp ipv4 rt-filter
show bgp ipv4 rt-filter 65000:2:65000:320/96 detail
show bgp neighbors 2.2.2.2
show bgp ipv4 rt-filter neighbors 2.2.2.2 advertised-routes
show bgp ipv4 rt-filter neighbors 2.2.2.2 routes
show bgp vpnv6 unicast summary
show route vrf LAB32-6VPE ipv6
```

Use summary for session state/counts, the RTC table and detail for local versus learned membership, and neighbor details for negotiated capability, policy names and advertisement counters. Empty initial listings alone did not prove a configuration failure. Check VPN routes and end-to-end traffic separately. The last route command above is a recommended check, not a claimed historical capture.

```cisco
! R1
ping ipv6 2001:DB8:320:2::2 source 2001:DB8:320:1::1
! R2
ping ipv6 2001:DB8:320:1::1 source 2001:DB8:320:2::2
```

## Remaining limits and optional follow-up

An unmatched-RT negative test, before/after VPN advertisement comparison and packet-level RTC capture remain unexecuted in the recovered evidence. A future controlled test could vary one import interest while preserving the service RT and compare advertisements. No such changes or failure tests were performed during documentation collection.

Complete historical LAB34 running-configs were not pasted in its recovered messages. Four later complete sanitized configs were collected. The R1 follow-up succeeded at privileged EXEC after the initial incomplete reads. These are later shared-lab snapshots, not exact historical LAB34 end-state backups.

## Suggested rollback (not executed)

On each PE, remove `address-family ipv4 rt-filter` under the corresponding neighbor, then remove the global RTC AF and commit after reviewing the candidate. Review dependencies before doing this in a shared environment. This removes the RTC addition, not the VPN services. No rollback was run for this documentation task.

## Sources

Primary: user messages and attachment in Análise BGP LU, chat ID `6b0cfba6-73f0-83e8-8e61-fbdb3779000b`. The source chat also references chapter 12, Route Target Constraint, of `CCIP_CCIE.epub`; that book reference is inherited context, not a newly verified excerpt. Protocol reference: [RFC 4684](https://www.rfc-editor.org/rfc/rfc4684).

## Current shared-environment snapshot — 2026-12-08

[Complete sanitized running-configs for R1, XR1, XR2 and R2](../../snapshots/2026-12-08_041358-0300/README.md) were collected live via EVE-NG Telnet on **2026-12-08, 04:13:58–04:14:08 America/Sao_Paulo (07:13:58–07:14:08 UTC)**. This is one shared snapshot referenced by LABs 34, 35 and 36, not the exact historical end state of any individual lab. Earlier snapshots and original CLI evidence are preserved.

Each device was collected with `terminal length 0`; hostname, configuration header, final `end`, expected EXEC prompt and two identical consecutive captures were checked. Secrets were sanitized before publication. No configuration, commit, save or reload was performed on the routers. This records running state only; startup persistence and operational tests were not revalidated.
