# LAB 23 — BGP Labeled Unicast

Session documented: 2026-11-30, America/Sao_Paulo. Original router UTC timestamps are retained.

**Completed in the agreed scope: BGP-LU label distribution and IP connectivity. No data-plane MPLS label proof is claimed.** Direct historical CLI verifies XR1 local label 3, its reception at R1, and R2 IP connectivity. The later XR2 LU result is preserved as a prior assistant report because its original CLI was not returned.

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

- [Original CLI with message IDs](CLI-OBSERVED.md): all recovered user-pasted CLI from the two relevant conversation excerpts.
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
- Complete final XR1/XR2/R2 configurations and LAB 23 persistence checks are missing. Proposed commands must not be treated as final device backups.
- LAB 22 FlowSpec and earlier SRMS/LDP tests remain separate. Their results and backups are not LAB 23 evidence.
- Completion records the scope agreed in the conversation; missing historical evidence does not require replaying previous tests or changing the lab.

## Review commands

Historical commands: see CLI-OBSERVED.md. For a future evidence-only follow-up, the conversation proposed `show bgp ipv4 labeled-unicast summary` and `show bgp ipv4 labeled-unicast 203.0.113.24/32 detail` on XR2. They are not recorded as newly executed here. Recovering the original post-change XR2 output and final running-configs would close the documentation gap. A separate data-plane experiment would need evidence of actual label forwarding.

## Provenance

- [Próximo lab SR TE](https://chatgpt.com/c/6afbb8c6-3b30-83e8-ab14-6be459107b14): recovered messages from 04:23–04:27 UTC; XR1 origination, R1 reception, initial XR capability state, proposed configs.
- [Análise BGP LU](https://chatgpt.com/c/6b0cfba6-73f0-83e8-8e61-fbdb3779000b): R2 CLI and ping, R1 BGP config/route/labels, later assistant summary and closure request.
- Both history reads requested 10 turns and returned 5 turns with no older cursor. This is a retrieval boundary, not a claim that the original conversations contain only five turns.
- Later XR2 claims above come from assistant message b504a07b-57cf-45de-8a3b-6a13e850ee34. Original user CLI for those claims was not exposed.
