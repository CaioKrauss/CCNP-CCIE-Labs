# LAB 18 — BGP Multipath / ECMP and Failover

I kept the same prefix from LAB 17 and looked at both paths on XR1. This time I wanted to see whether both made it into the routing table as multipath and what I could verify about failover. I compared that with the way ADD-PATH advertises routes to a peer.

At 05:34:22 UTC on 17 November 2026 I recorded two BGP paths and two multipath descriptors on XR1. My notes say I completed the failover test. The CLI I have is from after recovery, so I can’t measure convergence or reconstruct the failure interval.

## My topology

```text
R1 AS 65101 -- eBGP -- XR1 AS 65000 -- iBGP -- XR2 AS 65000 -- eBGP -- R2 AS 65102
  10.0.13.1             1.1.1.1               2.2.2.2
```

The session uses IOS XRv 6.3.1 and the existing LAB 17 topology. XR1 knows both alternatives without requiring ADD-PATH from a route reflector.

## What I configured

A new read-only collection at **05:48–05:49 UTC on 2026-11-17** captured all four routers. XR1's actual configuration contains:

```cisco
router bgp 65000
 bgp bestpath as-path multipath-relax
 address-family ipv4 unicast
  maximum-paths eibgp 2
```

XR2 applies `EBGP-R2-ECMP-IN` inbound from 10.0.24.2 and sets LOCAL_PREF 200 for 198.51.100.0/24. R1 sends community 65101:200 using LAB16-COMM; its running-config displays the same community as decimal 4266459336.

[Complete running-configs and collection details](configs/LAB17-BGP-MULTIPATH-2026-11-17/README.md) are now available. The older 05:23 UTC backup remains historical. This collection did not repeat the failover or capture new operational forwarding outputs.

## What I observed

| Check | What I saw |
|---|---|
| Sessions | XR1 peers 2.2.2.2 (AS 65000) and 10.0.13.1 (AS 65101) have numeric received-prefix counts: 2 and 1 |
| Prefix | 198.51.100.0/24: 2 available paths; best #2 |
| R1 path | AS 65101; next-hop 10.0.13.1; LOCAL_PREF 200; metric 0; external, best, multipath; community 65101:200 |
| XR2 path | AS 65102; next-hop 2.2.2.2; LOCAL_PREF 200; metric 0; internal, multipath, backup, add-path |
| RIB | Both next-hops marked BGP multi path; distance 20; tag 65101 |
| Backup indicator | Number of pic paths 1, type internal and external |
| Advertisement | Best path advertised to 2.2.2.2; alternative says Not advertised to any peer |
| Recovery context | eBGP uptime 00:00:41; prefix last modified at 05:33:41 UTC; conversation identifies this as restored peering |
| Failure / forwarding | Failure-stage CLI, CEF output, packet counters and loss/timing measurements unavailable |

Commands actually captured:

```cisco
show bgp summary
show bgp ipv4 unicast 198.51.100.0/24
show route 198.51.100.0/24
```

## What I still need to check in CEF

I could count two paths in BGP and see two multipath descriptors in the RIB. To find out how traffic was split, I’d need the CEF entries and counters for more than one flow.

- **Multipath/ECMP** enables multiple eligible forwarding paths. Two BGP paths alone do not prove ECMP; this capture additionally shows both RIB descriptors marked multipath. CEF and traffic evidence are still needed to document actual distribution.
- **ADD-PATH** advertises multiple paths for the same prefix when negotiated and selected by policy. It does not require Multipath; Multipath does not require ADD-PATH when the router already knows the paths. Default best-path advertisement remains subject to BGP export and loop-prevention rules.
- **Backup/PIC flags are not a timing measurement.** The local `add-path` flag does not prove multiple paths were sent. Here the alternative is explicitly not advertised; no negotiated ADD-PATH exchange or PIC scalability test is established.

**Limit:** failover completion is reported in the conversation, while only recovery state is supported by the recovered user CLI. No lossless, sub-50-ms, equal traffic split, FIB backup programming or LAB 19 PIC result is claimed. ADD-PATH can reduce path hiding, but it cannot supply paths the sender never learned or make unequal paths eligible for ECMP.

**Evidence:** [Original CLI](evidencias/LAB17-BGP-MULTIPATH-2026-11-17/CLI-OBSERVED.md) · [Config status](configs/LAB17-BGP-MULTIPATH-2026-11-17/README.md) · [LAB 17 and path hiding](LAB16-BGP-POLICY-BESTPATH-IOSXR.md).
