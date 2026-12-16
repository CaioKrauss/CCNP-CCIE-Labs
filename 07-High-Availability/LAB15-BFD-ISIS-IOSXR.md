# LAB 16 — BFD + IS-IS

After looking at the backup path in LAB 15, I went back one step. How would IS-IS learn that the link had failed? I tried to bring up BFD between the XRs so I could separate detection time from forwarding recovery.

My later notes say neither BFD session reached UP. The XR backup I have shows IS-IS with no BFD directives, so I can’t use that snapshot to reconstruct the test.

## My topology

The shared session uses IOS XR 6.3.1 on XR1 and XR2, with two direct links and IS-IS metrics 10 and 100. The available backup does not identify which interface participated in the earlier BFD test.

## What I configured

No BFD configuration has been reconstructed. Its absence from the historical snapshot cannot establish whether an earlier configuration was removed, rejected or never committed.

## What I observed

| Check | Evidence available |
|---|---|
| IS-IS configuration | Present in the historical XR1/XR2 running configs |
| BFD configuration / session state | Not present in the supplied collection |
| Negotiated timers / discriminator | Unavailable |
| IS-IS reaction to BFD failure | Unavailable |
| Traffic loss / recovery time | Unavailable |

## What I need before timing BFD

I’d start the next run by saving the BFD state on both routers at the same time. Without a session reaching UP, I have no detection interval to measure.

**Limit:** no success or failure is inferred. A protocol timer is not a measured outage. A later show run alone will not recover a removed historical BFD configuration.

**Evidence:** [Shared XR snapshot](../03-Segment-Routing/configs/LABS12-16-2026-11-17/README.md) · [Coverage and outstanding sources](../03-Segment-Routing/evidencias/LABS12-16-2026-11-17/COLLECTION-AND-COVERAGE.md).

I kept the 05:23 UTC snapshot from 17 November 2026 for reference. It captures one point in the session and leaves the intermediate states open.

## What I found in my notes on 7 December 2026

A recovered **prior assistant summary** from 2026-11-17 describes BFD/IS-IS configuration being attempted on both XRs and the BFD client/process being associated with IS-IS, but **no BFD session reached UP**. It reported `Unknown/Retry: 2`, `UP: 0`, with XR2 BFD adjacency in `Init` in the historical test. Therefore **fast BFD failure detection and convergence were not validated**.

I’m keeping the earlier assistant summary separate from my device output.

## What I verified on 16 December 2026

I found the original changes in both XR commit histories. On 17 November I enabled IPv4 BFD under IS-IS on both links with a 300 ms minimum interval and a multiplier of 3. About six minutes later I removed those settings. That explains why both links now show BFD disabled. The commits recover the configuration sequence, but I still don't have the November session output to verify the reported states.

[XR1 commit history](../03-Segment-Routing/evidencias/LABS14-16-2026-12-16/history/XR1.txt) · [XR2 commit history](../03-Segment-Routing/evidencias/LABS14-16-2026-12-16/history/XR2.txt) · [XR1 sessions](../03-Segment-Routing/evidencias/LABS14-16-2026-12-16/outputs/XR1.txt) · [XR2 sessions](../03-Segment-Routing/evidencias/LABS14-16-2026-12-16/outputs/XR2.txt) · [Full report and snapshots](../03-Segment-Routing/evidencias/LABS14-16-2026-12-16/README.md)
