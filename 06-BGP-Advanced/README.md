# My Advanced BGP Labs

I kept coming back to 198.51.100.0/24. First I changed which path won. Then I looked at how many paths I could install, advertise or keep as backups. Reusing the prefix made it easier to compare the behavior across labs.

| Lab | What I tested | Result documented |
|---|---|---|
| [17 — Policy and best path](LAB16-BGP-POLICY-BESTPATH-IOSXR.md) | MED, communities, LOCAL_PREF and iBGP propagation | Community/LOCAL_PREF and RIB choices validated; MED test state preserved; earlier prepending evidence pending |
| [18 — Multipath / ECMP and failover](LAB17-BGP-MULTIPATH-ECMP-IOSXR.md) | Two paths, recovery and ADD-PATH distinction | Restored BGP/RIB multipath state captured; four running-configs collected; FIB and failure measurements pending |
| [19 — BGP PIC Edge / Core](LAB18-BGP-PIC-EDGE-CORE-IOSXR.md) | Installed BGP backup and Local-LFA transport protection | Historical Core CEF failover; live restored state and four saved configs; timing unmeasured |
| [20 — ADD-PATH + Route Reflection](LAB19-BGP-ADD-PATH-RR-IOSXR.md) | Negotiated Send/Receive and alternate path visibility | Historical failover/recovery; current Path ID 3, single CEF exit and four saved configs |
| [21 — Advanced Route Reflection](LAB20-BGP-ROUTE-REFLECTION-ADVANCED.md) | Originator-ID, Cluster-List and loop prevention | Four real configs; cluster rejection/recovery; temporary R1 state and unresolved XR1 OL-bit; Originator rejection evidence pending |
| [22 — BGP RTBH](LAB21-BGP-RTBH.md) | Community-triggered discard and withdrawal | Historical XR2 Null0; four saved configs and live recovery; historical direct evidence partial |
| [23 — BGP FlowSpec](LAB22-BGP-FLOWSPEC.md) | Destination/UDP/53 rule distribution | Control plane validated; local install unsupported; packet drop NOT demonstrated; four saved configs |
| [24 — BGP Labeled Unicast](LAB23-BGP-LU/README.md) | XR1 label 3, R1 reception and R2 IP reachability | Completed agreed scope; 5/5 ping; later XR2 LU CLI and final configs not recovered; MPLS data-plane label proof NOT claimed |

[Original CLI](evidencias/LAB16-BGP-2026-11-17/CLI-OBSERVED.md) · [Shared XR configs](../03-Segment-Routing/configs/LABS12-16-2026-11-17/README.md)

**Next topics:** XR1 OL-bit investigation, missing Originator-ID rejection evidence, measured PIC and RPKI. LAB 20 validates negotiated ADD-PATH in the current two-XR setup. Two paths in BGP do not by themselves establish two forwarding paths.

## LAB 29 — RPKI ROV

[Full LAB 29 record](LAB28-BGP-RPKI-ROV/) — I filtered the Invalid path from AS65102 and verified that the path through AS65101 remained available while the session stayed Established.


## LAB 35 — Route Target Constraint

[Full LAB 35 record](LAB34-BGP-RTC/) — I watched the RTC count go from zero to three interests on each PE. IPv6 still worked both ways. I didn’t test suppression of an unmatched RT.
