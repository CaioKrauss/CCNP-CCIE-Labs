# LAB 24 — BGP Labeled Unicast

I started with a simple question. If XR1 allocated a label, could I find that same value on R1? I traced label 3 across the session, then checked IP reachability from R2. I didn’t capture the label stack on the wire.

I documented the session on 30 November 2026 in São Paulo and kept the original UTC timestamps from the routers.

I can verify XR1’s local label and R1’s received label directly. The later XR2 result comes from an earlier assistant summary. I don’t have the corresponding XR2 CLI.

## Topology and addressing

```text
R1 (AS 65101) --- XR1 (AS 65000) --- XR2 (AS 65000) --- R2 (AS 65102)
RID 3.3.3.3       RID 1.1.1.1        RID 2.2.2.2        ping source 4.4.4.4
10.0.13.1  <-->   10.0.13.2
                                    10.0.24.1 <--- R2 next-hop
                 local test prefix: 203.0.113.24/32
R1 initial test prefix: 203.0.113.23/32
```

Logical lab topology from the conversation; this is not a packet trace. XR1/XR2 peer using 1.1.1.1 and 2.2.2.2 in AS 65000. R2 CEF resolves its destination via FastEthernet0/0. The recovered CLI does not establish all physical ports, transit masks, XR interconnect addresses or R2 interface address; these are deliberately omitted. Loopback23 on XR1 appears in the proposed configuration, not in a recovered interface running-config.

## Evidence and configuration files

- [Original CLI with message IDs](CLI-OBSERVED.md): all recovered CLI from my tests from the two relevant conversation excerpts.
- [Configuration coverage](CONFIGURATION-COVERAGE.md): observed R1 BGP section and exact historical XR proposals, clearly separated.
- No fresh router collection, traffic test, commit, write memory or reload was performed for this documentation.

## Test sequence and results

| Stage | Original evidence | Result / boundary |
|---|---|---|
| R1-originated 203.0.113.23/32 | R1 advertises prefix but labels show `nolabel/nolabel`; XR1 LU neighbor routes returns no rows | No labeled origination from R1 proved; do not diagnose a definitive platform bug from this alone |
| XR1-originated 203.0.113.24/32 | 04:25:03 UTC: `Local Label: 3 (with rewrite)`, local best path | Label allocation visible; same early snapshot says `Not advertised to any peer` |
| Subsequent R1 reception | `show ip bgp 203.0.113.24`: `mpls labels in/out nolabel/imp-null` | XR1 → R1 labeled advertisement received |
| XR1/R1 capability | 04:26:00 UTC: Established, IPv4 Labeled-unicast advertised and received; one LU prefix advertised | LU capability and advertisement observed |
| Initial XR1/XR2 state | 04:27 UTC: Established, only IPv4 Unicast, VPNv4 and FlowSpec capabilities listed | Established alone did not establish LU negotiation |
| Later XR1 → XR2 stage | Prior assistant reports `Received Label 3`, `valid, internal, best, labeled-unicast`, RIB installation and `labels imposed {ImplNull ImplNull}` | Report preserved; original post-change XR2 CLI unavailable in recovered history |
| XR2 → R2 IP route | R2: AS path 65000, next-hop 10.0.24.1, valid/external/best, BGP 65102 AD 20 | BGP route and RIB installation observed; `MPLS label: none` |
| R2 CEF | `flags rib only nolabel, rib defined all labels`, recursive via 10.0.24.1, FastEthernet0/0 | No R2 label imposition demonstrated |
| Connectivity | `ping 203.0.113.24 source 4.4.4.4`: 5/5, 36/46/56 ms | IP reachability from this source to this destination observed |

Early empty advertised-routes output and later successful R1 reception are separate snapshots, not contradictory final-state claims. The IPv4 advertised-routes listing at 04:26 shows 203.0.113.24/32 as Local, next-hop 10.0.13.2.

## Key original outputs

```text
XR1:
    Local Label: 3 (with rewrite);

R1:
      mpls labels in/out nolabel/imp-null

R2:
      MPLS label: none
203.0.113.24/32, epoch 0, flags rib only nolabel, rib defined all labels
  recursive via 10.0.24.1
    attached to FastEthernet0/0

R2#ping 203.0.113.24 source 4.4.4.4
Success rate is 100 percent (5/5), round-trip min/avg/max = 36/46/56 ms
```

These are selected excerpts; the adjacent evidence file retains complete recovered CLI messages.

## Conclusions and limitations

- The label value observed is 3 / Implicit NULL. Neither that control-plane binding nor a successful ping proves a non-null MPLS service label was present on packets in transit.
- The conversation's later summary describes XR1 → XR2 LU distribution as successful. This documentation does not promote that summary to verified original CLI.
- No packet capture, correlated forwarding counters, transit swap/pop proof, or complete MPLS label stack was recovered.
- No SRMS participation or LDP ↔ SR-MPLS data-plane interworking was established by these tests.
- Complete final XR1/XR2/R2 configurations and LAB 24 persistence checks are missing. Proposed commands must not be treated as final device backups.
- LAB 23 FlowSpec and earlier SRMS/LDP tests remain separate. Their results and backups are not LAB 24 evidence.
- When I revisit this, I’ll correlate the CE route with the label entries and packet counters before drawing any conclusions about transit forwarding.

## Review commands

Historical commands: see CLI-OBSERVED.md. For a future evidence-only follow-up, the conversation proposed `show bgp ipv4 labeled-unicast summary` and `show bgp ipv4 labeled-unicast 203.0.113.24/32 detail` on XR2. They are not recorded as newly executed here. Recovering the original post-change XR2 output and final running-configs would close the documentation gap. A separate data-plane experiment would need evidence of actual label forwarding.

## Provenance

- [Next SR-TE lab](https://chatgpt.com/c/6afbb8c6-3b30-83e8-ab14-6be459107b14): recovered messages from 04:23–04:27 UTC; XR1 origination, R1 reception, initial XR capability state, proposed configs.
- [BGP LU analysis](https://chatgpt.com/c/6b0cfba6-73f0-83e8-8e61-fbdb3779000b): R2 CLI and ping, R1 BGP config/route/labels, later assistant summary and closure request.
- My archive covers five turns from each conversation. It leaves gaps in the sequence.
- I trace the later XR2 report to assistant message `b504a07b-57cf-45de-8a3b-6a13e850ee34`. I’m missing the original CLI for that step.
