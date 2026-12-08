# My Advanced BGP Labs

| Lab | What I tested | Result documented |
|---|---|---|
| [16 â€” Policy and best path](LAB16-BGP-POLICY-BESTPATH-IOSXR.md) | MED, communities, LOCAL_PREF and iBGP propagation | Community/LOCAL_PREF and RIB choices validated; MED test state preserved; earlier prepending evidence pending |
| [17 â€” Multipath / ECMP and failover](LAB17-BGP-MULTIPATH-ECMP-IOSXR.md) | Two paths, recovery and ADD-PATH distinction | Restored BGP/RIB multipath state captured; four running-configs collected; FIB and failure measurements pending |
| [18 â€” BGP PIC Edge / Core](LAB18-BGP-PIC-EDGE-CORE-IOSXR.md) | Installed BGP backup and Local-LFA transport protection | Historical Core CEF failover; live restored state and four saved configs; timing unmeasured |
| [19 â€” ADD-PATH + Route Reflection](LAB19-BGP-ADD-PATH-RR-IOSXR.md) | Negotiated Send/Receive and alternate path visibility | Historical failover/recovery; current Path ID 3, single CEF exit and four saved configs |
| [20 â€” Advanced Route Reflection](LAB20-BGP-ROUTE-REFLECTION-ADVANCED.md) | Originator-ID, Cluster-List and loop prevention | Four real configs; cluster rejection/recovery; temporary R1 state and unresolved XR1 OL-bit; Originator rejection evidence pending |
| [21 â€” BGP RTBH](LAB21-BGP-RTBH.md) | Community-triggered discard and withdrawal | Historical XR2 Null0; four saved configs and live recovery; historical direct evidence partial |
| [22 â€” BGP FlowSpec](LAB22-BGP-FLOWSPEC.md) | Destination/UDP/53 rule distribution | Control plane validated; local install unsupported; packet drop NOT demonstrated; four saved configs |
| [23 â€” BGP Labeled Unicast](LAB23-BGP-LU/README.md) | XR1 label 3, R1 reception and R2 IP reachability | Completed agreed scope; 5/5 ping; later XR2 LU CLI and final configs not recovered; MPLS data-plane label proof NOT claimed |

[Original CLI](evidencias/LAB16-BGP-2026-11-17/CLI-OBSERVED.md) Â· [Shared XR configs](../03-Segment-Routing/configs/LABS12-16-2026-11-17/README.md)

**Next topics:** XR1 OL-bit investigation, missing Originator-ID rejection evidence, measured PIC and RPKI. LAB 19 validates negotiated ADD-PATH in the current two-XR setup. Two paths in BGP do not by themselves establish two forwarding paths.

## LAB 28 â€” RPKI ROV

[Full LAB 28 record](LAB28-BGP-RPKI-ROV/): static origin validation, AS65101 Valid / AS65102 Invalid, XR2 rejection policy and preserved Established session. Historical XR1 BGP block, real CLI and current full configs are included. LAB28 is RPKI ROV; the proposed repeated PIC lab was removed.


## LAB 34 â€” Route Target Constraint

[Full LAB34 record](LAB34-BGP-RTC/): RT-Filter negotiation, RT membership exchange, convergence observations and preserved 6VPE connectivity. Includes original CLI and a later sanitized configuration snapshot.
