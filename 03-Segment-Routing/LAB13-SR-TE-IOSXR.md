# LAB 14 — SR Traffic Engineering

With a second link between XR1 and XR2, I could finally test steering. I wanted traffic matching Color 100 to take the higher-cost link. The question was whether the bytes switched on that link would back up the policy state.

I can confirm the committed policy from the backup. My later notes describe the policy as UP, but I don't have the original counters to verify steering.

## My topology

```text
XR1 1.1.1.1 ===== Gi0/0/0/0: 10.0.12.0/30, metric 10 ===== XR2 2.2.2.2
            ===== Gi0/0/0/2: 10.0.12.4/30, metric 100 =====
```

Both routers run IOS XR 6.3.1. The alternative interface addresses are 10.0.12.5 and 10.0.12.6.

## What I configured

XR1's collected configuration contains:

```cisco
segment-routing
 traffic-eng
  segment-list name LINK-ALTERNATIVO
   index 10 mpls label 24004
  policy SRTE-XR2
   color 100 end-point ipv4 2.2.2.2
   candidate-paths
    preference 100
     explicit segment-list LINK-ALTERNATIVO
```

The snapshot also retains color 100 policies for global prefix 172.20.2.1/32 and VPN prefix 172.20.200.2/32. Both XRs have VRF `SRTE-LAB`, RT 65000:100 and VPNv4 neighbor configuration. XR1 applies `IBGP-XR2-BASE` to IPv4 input and `SRTE-COLOR-VPN` to VPNv4 input.

## What I observed

| Check | Evidence available |
|---|---|
| Policy / segment list | Present in committed XR1 running-config |
| Alternative link | Configured on both XRs with IS-IS metric 100 |
| Color / VPN configuration | Present; operational route color and resolution not captured here |
| Policy state / BSID / forwarding | Earlier operational outputs unavailable |
| Traffic steering / delivery | No recoverable test output in this collection |

## How I’d verify steering

When I revisit Color 100, I’ll check the current meaning of the adjacency label first. Then I’ll send one matching flow and compare both interface counters before and after.

**Limit:** do not replay label 24004 without checking its current local meaning. In LAB 13's earlier XR1 LFIB it identified an LDP FEC for 3.3.3.3/32; the later SR-TE configuration uses the same number, but its contemporaneous LFIB is missing. I cannot infer label identity across snapshots or infer a platform defect from missing evidence.

**Evidence:** [XR1/XR2 snapshot](configs/LABS12-16-2026-11-17/README.md) · [Coverage and missing evidence](evidencias/LABS12-16-2026-11-17/COLLECTION-AND-COVERAGE.md).

I kept the 05:23 UTC snapshot from 17 November 2026 for reference. It captures one point in the session and leaves the intermediate states open.

## What I found in my notes on 7 December 2026

A recovered **prior assistant summary** of the 2026-11-17 lab described the SR policy as **UP**, the segment list as accepted, and a Binding-SID **24010** as programmed. The same summary reported that forwarding continued through primary `Gi0/0/0/0`, with `Bytes Switched 0` on the expected steered path, so **Color 100 steering was not demonstrated**. L3VPN reachability was reported successful, but that alone does not establish SR-TE steering.

I only have the earlier assistant summary for this part. To close the gap I’d match a specific flow to the policy and watch the alternate interface counters. A limitation in XRv 6.3.1 is still only a hypothesis.

## What I verified on 16 December 2026

I got **20/20 replies** from `172.20.200.2` in `SRTE-LAB` once XR1 had a CEF entry. The useful part was seeing where those packets went. XR1 received Color 100 and VPN label 24017, yet CEF still pointed to `10.0.12.2` on `Gi0/0/0/0`. The counters for binding SID 24012 and adjacency SID 24004 stayed at zero. I could reach the remote loopback, but I still couldn't demonstrate steering over the second link.

I temporarily originated just the VPN /32 on XR2 and tested per-VRF labels. I rolled back each trial and checked both XR configurations against my starting point. I left the shared global table alone.

[XR1 forwarding and ping](evidencias/LABS14-16-2026-12-16/trials/4/XR1.txt) · [XR2 advertisement and rollback](evidencias/LABS14-16-2026-12-16/trials/4/XR2.txt) · [Full report and snapshots](evidencias/LABS14-16-2026-12-16/README.md)
