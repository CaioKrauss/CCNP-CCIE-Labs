# LAB 15 — LFA / TI-LFA with IS-IS

I reused the two XR links from my SR-TE lab. This time I wanted to know which repair XR1 would use if the primary link failed. The distinction I needed to make was between an ordinary local LFA and a TI-LFA repair.

I could verify the FRR configuration on XR1. My notes describe Local-LFA taking over, but I don’t have the original repair output to identify the mechanism independently.

## My topology

The shared snapshot has two XR1–XR2 links: Gi0/0/0/0 with IS-IS metric 10 and Gi0/0/0/2 with metric 100. See the [LAB 14 topology](LAB13-SR-TE-IOSXR.md).

## What I configured

XR1's committed configuration contains:

```cisco
router isis CORE
 interface GigabitEthernet0/0/0/0
  point-to-point
  address-family ipv4 unicast
   fast-reroute per-prefix
   fast-reroute per-prefix ti-lfa
   metric 10
```

The collected XR2 configuration has no corresponding FRR directives. This snapshot therefore does not establish symmetric protection.

## What I observed

| Check | Evidence available |
|---|---|
| Per-prefix FRR / TI-LFA enabled | Confirmed in XR1 running-config |
| Alternate link configuration | Present on both XRs |
| Computed backup / repair labels | Operational output unavailable |
| Failure, repair and recovery | Historical test output unavailable |
| Loss / convergence time | No measured result available |

## What I’d capture before a failure

For the next run I want the repair details before I shut the primary link. Once the link is back up, the running config alone won’t tell me which backup handled the traffic.

**Limit:** “partial evidence” is a documentation status, not a claim that the test failed. I have not assigned a sub-50-ms result, a repair stack, or a success rate without the original outputs.

**Evidence:** [Shared XR configs](configs/LABS12-16-2026-11-17/README.md) · [Collection and coverage](evidencias/LABS12-16-2026-11-17/COLLECTION-AND-COVERAGE.md).

I kept the 05:23 UTC snapshot from 17 November 2026 for reference. It captures one point in the session and leaves the intermediate states open.

## What I found in my notes on 7 December 2026

A recovered **prior assistant summary** from 2026-11-17 reported a Local-LFA fallback after shutting the primary `Gi0/0/0/0`, with forwarding switching to `Gi0/0/0/2`. A long ping was summarized as **91% success, with nine packets lost**. The conversation later explicitly reconfirmed that the IS-IS reroute lab had already been performed.

I confirmed later that I had run this exercise. The numbers come from a summary. I can’t use them to claim sub-50-ms recovery or establish that TI-LFA handled the failure.

## What I verified on 16 December 2026

I traced `2.2.2.2/32` through IS-IS, the routing table and CEF on XR1. The primary path used `10.0.12.2` on `Gi0/0/0/0`. The repair used `10.0.12.6` on `Gi0/0/0/2`. I had enabled per-prefix TI-LFA, but XR1 identified the installed backup as **Local-LFA**. I left both links up, so this check tells me which repair was ready without giving me a new convergence time.

[XR1 routing and CEF output](evidencias/LABS14-16-2026-12-16/outputs/XR1.txt) · [Configuration history](evidencias/LABS14-16-2026-12-16/history/XR1.txt) · [Full report and snapshots](evidencias/LABS14-16-2026-12-16/README.md)
