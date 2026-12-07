# Documentation Changes

## 2026-12-07 — English documentation throughout the repository

- Translated the remaining Portuguese LAB24–29 guides, reconstruction procedures, provenance notes, tables, image captions and editorial evidence headers into English.
- Preserved CLI commands, original outputs, configuration backups, images and stable file paths. Regenerated checksums for changed published files.
- Kept the separate Notion notebook unchanged. This was a documentation-only update; no router commands or tests were run.

## 2026-12-06 — LABs 27, 28 and 29

- Recovered 28 original user CLI messages and five original LAB27 screenshots, preserving DSCP0, EF46, TC5 and same-packet EF/TC5 evidence.
- Documented XRv QoS commit failures and unproven policy remarking; static RPKI ROV filtering; maximum-prefix CEASE, GTSM, MD5 failure/recovery.
- Captured four complete current running-configs via existing EVE-NG consoles; separated current snapshots, historical evidence and reconstructed procedures.
- Sanitized authentication secrets and encrypted password values. No routing changes, failure replay or persistence claim. LAB28 is RPKI, not a repeated PIC lab.

## 2026-12-01 — LAB 24 Inter-AS MPLS L3VPN

- Recovered historical Option A/B/C CLI from BGP LU analysis; documented both Option B recursion fixes and adapted C transport recovery.
- Published four live running-configs, two IOS startup-configs, full VPNv4 supplements, persistence evidence and hashes.
- Recorded stale R1/R2 startup and four referenced-but-missing XR2 policies; no routing changes, save, commit or failure replay.
- Preserved earlier labs; classic inter-AS BGP-LU Option C remains unvalidated.

## 2026-11-30 — LAB 22 BGP FlowSpec

- Preserved historical user CLI and freshly collected four running-configs, two startup-configs and persistence responses.
- Confirmed IPv4 FlowSpec negotiation, XR1 generation/advertisement and XR2 reception of UDP/53 rule for 198.51.100.77/32.
- Recorded XR1 first-policy Null-object error as user-reported history and XR2 raw local-install rejection (FS MGR: Not supported).
- Control plane validated; packet drop NOT demonstrated on the tested XRv 6.3.1. No rule change or local-install retry.


## 2026-11-25 — LAB 20 Advanced Route Reflection

- Collected four real running-configs and live RR/IS-IS evidence; preserved historical user CLI separately.
- Verified Originator-ID/Cluster-List and historical cluster-test disappearance/recovery; marked missing Originator-ID rejection evidence.
- Recorded temporary R1 AS65000/static workaround and XR1 OL=1 without explicit set-overload-bit.
- Verified empty-candidate XR commits and R2 write memory; preserved R1 pre-LAB20 startup without saving its temporary state.

## 2026-11-18 — LAB 19 ADD-PATH + Route Reflection

- Published four live running-configs, two matching IOS startup-configs, hashes and persistence responses.
- Preserved historical negotiation, failure and recovery CLI separately from the fresh 19:36–19:37 UTC collection.
- Confirmed Send/Receive, XR1 advertisement of AS65101 and XR2 Path ID 3 with a single active CEF exit via R2.
- Corrected the earlier neighbor-capability assumption against actual XR 6.3.1 configuration. No failure replay or convergence-speed claim.

## 2026-11-18 — LAB 18 BGP PIC Edge / Core

- Collected complete XR1/XR2/R1/R2 running configurations live; executed XR commit (no pending changes) and IOS write memory (OK), comparing IOS startup with running.
- Published six configuration files, hashes, persistence manifest and live CLI; preserved prior snapshots.
- Recovered historical Core failure-stage CLI: unchanged BGP next-hop with alternate CEF adjacency. Earlier Edge failure-stage raw CLI remains unretrieved; no timing or packet-loss claim is made.

## 2026-11-17 — Current LAB 17 running-configs collected

- Collected XR1/XR2/R1/R2 directly at 02:48–02:49 São Paulo; published complete running-configs and hashes; retained transcripts and the detailed manifest locally.
- Confirmed XR1 mixed eBGP/iBGP multipath configuration and XR2 LOCAL_PREF policy. Replaced the current-config pending notice; kept the earlier export historical.
- Owner confirms LAB 13–15 operational evidence exists in the source chat. Older-turn access remains blocked by the available retrieval; no result was invented or retested.


## 2026-11-17 — LAB 17 and corrected snapshot scope

- Added original LAB 17 recovery-state CLI, a concise guide and a configuration-gap README, preserving the existing folder scheme.
- Documented BGP/RIB multipath, reported failover, and ADD-PATH vs Multipath without inferring FIB traffic distribution or negotiated ADD-PATH.
- Superseded the earlier final-snapshot wording: the 05:23 UTC backup predates the recovered LAB 17 output at 05:34 UTC. Raw historical backups remain unchanged; fresh configurations and missing test logs are requested.
- Reused LABs 12–16 without duplicates; retained their partial-evidence status.


## 2026-11-17 — Night labs 12–16 and shared XR snapshot

- Added LAB 12 SRMS/LDP with original SID/LFIB outputs and 20/20 pings each way; added LAB 16 BGP with chronological user CLI and final policy/RIB observations.
- Added LAB 13 SR-TE and LAB 14 LFA/TI-LFA as partial-evidence records, and LAB 15 BFD + IS-IS as evidence pending. Missing historical outputs are not reported as failed tests.
- Preserved the five original ZIP members once, linked across labs, and documented missing R1/R2 and intermediate configurations.
- Corrected the temporal interpretation: 02:23 -03:00 is 05:23 UTC, after the final recovered BGP checks. Documented original-byte hashes and the manifest's LF normalization.
- Updated root/topic indexes without replacing the earlier LAB 11 evidence. No router changes or new tests were performed.

## 2026-11-16 — Shorter, first-person study notes

- Rewrote my **12 completed lab guides** as compact first-person reports: **what I tested → configured → observed → learned**.
- Simplified the root and topic indexes, troubleshooting, automation guide, future-study pages and lab template. I kept practical commands and exact measured results.
- Preserved original device configs, CLI logs, manifests, screenshots and historical source details. For LAB 11, I moved the long original report to a separate **evidence archive** and linked it from the short guide.
- Checked internal Markdown link targets and reviewed the text configuration/evidence files for obvious credential directives. Raw captures were not silently rewritten.
- Clarified that **IGP state, programmed forwarding entries, ping and timed failover results are different types of proof**. I kept all not-tested limitations, including SR-TE and measured FRR time.

These edits are documentation only: **I did not rerun the EVE-NG devices or change router configurations**.

## 2026-11-13 — English public edition

- Rewrote all 27 existing Markdown documents in English and expanded the six completed lab guides with command purpose, observed results, interpretation, troubleshooting and explicit limits.
- Added the owner's original multicast and MPLS topology screenshots. No screenshot was fabricated or edited.
- Clarified that the MPLS collection validates CUST-A only. CE1_B/CE2_B are visible in the screenshot but were not collected; L2 devices remain reserved for later work.
- Translated editorial annotations in ten evidence files while preserving router-response lines. Configuration snapshot bytes remain unchanged.
- Updated the L3VPN SHA-256 manifest for the current published evidence bytes after translating headers. Original historical hashes in the multicast snapshot README retain their original-byte meaning.
- Corrected the outdated multicast configuration note that said snapshots were not published. Preserved the earlier LAB05 cleanup question as historical and linked its later resolution.
- Translated the automation utility's help, comments and messages. Kept callable names, CLI options, environment variables and legacy error-file suffixes compatible. Replaced the embedded management host with documentation placeholder 192.0.2.10; users must set --host for their environment. Declared Python 3.10+ as the supported baseline.
- Retained existing paths for link compatibility. Planned study areas are explicitly labeled as planned, with no invented operational results.

This is an editorial and publication update. No new multicast, fault-injection or customer-B test was performed, and no router configuration was changed as part of the rewrite. The separate Notion revision notebook remains in Portuguese.

