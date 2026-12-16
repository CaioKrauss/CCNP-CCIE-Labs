# LAB 21 — Advanced BGP Route Reflection

## How I checked the reflected route

I followed a route from XR2 through the reflector on XR1 to R1. On R1 I could still identify the originator, **2.2.2.2**, and the cluster it crossed, **1.1.1.1**. When the local Cluster-ID matched the one in the list, the route disappeared. I saw it return after removing the temporary RR configuration on R1.

**This is a temporary lab snapshot, not a definitive baseline.** At the time of this test, R1 used AS65000 and a static route to 2.2.2.2/32 through 10.0.13.2. XR1 still advertises IS-IS OL=1 without an explicit `set-overload-bit` line in its collected running-config. The cause remains unresolved.

All four running-configs were collected live on **2026-11-25, 22:52–22:53 America/Sao_Paulo** (2026-11-26, 01:52–01:53 UTC). Device timestamps are preserved as displayed. Persistence checks followed after review; their raw UTC timestamps are preserved. No rejection test was replayed.

## Actual topology

```text
XR2 (2.2.2.2, AS65000, RR client)
  |
XR1 (1.1.1.1, AS65000, RR)
  |
R1  (3.3.3.3, AS65000, RR client — temporary AS)

R2 (4.4.4.4, AS65102) peers by eBGP with XR2.
```

These are BGP roles, not a complete physical diagram. XR1 configures 2.2.2.2 and 3.3.3.3 as IPv4-unicast RR clients. R1 needs an ordinary iBGP neighbor to XR1; the client designation is configured on the RR. XR2 originates 172.20.2.1/32 from Loopback100. R2 is not a client of XR1.

[Real configurations and persistence](configs/LAB20-RR-TEMPORARY-2026-11-25/README.md) · [Raw evidence](evidencias/LAB20-RR-2026-11-25/README.md)

## Route reflection and loop prevention

An RR reflects eligible best routes learned from a client toward other clients and non-clients; routes learned from a non-client are reflected toward clients. Policies and loop checks still apply. This reduces the full-mesh requirement for clients.

ORIGINATOR_ID identifies the original BGP speaker inside the AS. A receiver recognizing its own BGP ID in this attribute should ignore the route. It is distinct from the Origin IGP/EGP/Incomplete attribute.

CLUSTER_LIST records reflector clusters traversed. An RR prepends its local Cluster-ID while reflecting; finding its own ID in an incoming list is a reason to ignore the route. These are optional non-transitive attributes. A shared Cluster-ID may be intentional for redundant RRs in one cluster; the test below deliberately makes R1 reject an already-reflected path.

Conceptual reference: [RFC 4456, sections 6–8](https://www.rfc-editor.org/rfc/rfc4456.html). Protocol rules explain the observations; they do not replace device evidence.

## Evidence sequence

Historical evidence comes only from my original messages in conversation `6afbb8c6-3b30-83e8-ab14-6be459107b14`. Assistant conclusions are not test evidence.

| Stage | What the raw CLI establishes | Evidence |
|---|---|---|
| Accepted route before cluster test | R1 ID 3.3.3.3, two received prefixes, best 172.20.2.1/32, RIB AD200; Originator 2.2.2.2 / Cluster list 1.1.1.1 | [Initial accepted state](evidencias/LAB20-RR-2026-11-25/history-1d807b2b-36f1-4694-9000-9bca09cfc6e5.txt) |
| R1 temporarily acting as RR | Two prefixes; accepted path explicitly says Received from a RR-client | [Intermediate RR state](evidencias/LAB20-RR-2026-11-25/history-e5c2d8df-a22e-4b59-a61d-42d40bda3d13.txt) |
| Matching cluster test | R1 ID remains 3.3.3.3; cluster-id 1.1.1.1 and neighbor RR-client configured; session established with zero prefixes; test route absent from BGP and RIB | [Cluster rejection state](evidencias/LAB20-RR-2026-11-25/history-9e519853-9691-4199-8541-a424d0d43e6f.txt) |
| Restoration | Two prefixes return; test route valid/internal/best and installed; R1 BGP section no longer contains cluster-id or RR-client | [Restored state](evidencias/LAB20-RR-2026-11-25/history-157af2ea-b2e4-414a-981a-f319bf952625.txt) |
| Fresh collection | XR2 locally originates the route; XR1 receives it from an RR-client and advertises it to 3.3.3.3; R1 shows the same Originator-ID and Cluster-List | [XR2](evidencias/LAB20-RR-2026-11-25/XR2-live-cli.txt), [XR1](evidencias/LAB20-RR-2026-11-25/XR1-live-cli.txt), [R1](evidencias/LAB20-RR-2026-11-25/R1-live-cli.txt) |

The cluster test is consistent with Cluster-List loop prevention. The captures show before/test/recovery states, not a packet capture or explicit internal rejection reason. An established session with zero prefixes is not a session failure.

**Originator-ID rejection remains unverified in this evidence package.** An earlier assistant summary reported success, but the available thread read returned only five recent turns and no older cursor. No user output showing R1 with duplicate ID 2.2.2.2 and the corresponding rejection was retrieved. The attribute itself and accepted/recovered state are confirmed. Obtain the original rejection output before marking that test complete.

## Temporary state and OL-bit

Current R1 excerpt, copied from its actual running-config:

```cisco
router bgp 65000
 bgp router-id 3.3.3.3
 bgp log-neighbor-changes
 neighbor 1.1.1.1 remote-as 65000
 neighbor 1.1.1.1 update-source Loopback0
!
ip route 2.2.2.2 255.255.255.255 10.0.13.2
```

R1's route lookup confirms this /32 is static, distance 1. Both R1 and XR1 IS-IS database outputs show XR1.00-00 with ATT/P/OL **0/0/1**. XR1's complete collected running-config has no explicit `set-overload-bit`. This does not establish why overload is active.

The static route is the reported underlay workaround. It must not become a permanent fix by documentation or by an unreviewed save. No removal, router restart, IS-IS change or fault injection was performed.

## Save review

| Device | Action and verified outcome |
|---|---|
| XR1 | Running reviewed; exclusive candidate empty; commit returned No configuration changes to commit. Running unchanged. OL-bit remains an open issue. |
| XR2 | Running reviewed; exclusive candidate empty; commit returned No configuration changes to commit. Running unchanged. |
| R2 | Running and startup already matched; write memory returned [OK]; equality checked again. Running unchanged. |
| R1 | **write memory deliberately not executed.** Current running contains temporary AS65000/static workaround; startup still contains the pre-LAB 21 AS65101 configuration. Both real states are retained separately. |

XR commit confirms there were no new changes to persist; it does not create a new commit ID or certify the configuration as a definitive baseline. R1 would load the older AS65101 state after a reload. Keeping that startup also means the current LAB 21 state is not reload-persistent. A later baseline decision must reconcile R1 with XR1's current client configuration.

## Remaining work

1. Retrieve the original CLI for the Originator-ID rejection stage, including duplicate BGP ID, established session, missing route and recovery.
2. Investigate XR1 OL-bit without assuming a cause. Compare running configuration, local/remote LSP state, startup/overload conditions and platform health.
3. Decide whether the next baseline keeps R1 in AS65000 or restores AS65101. Coordinate both ends; verify reachability without the workaround before removing the static route.
4. Only after that review, save R1 and capture startup/running equality. Do not overwrite this temporary snapshot with reconstructed configs.
5. Packet delivery, convergence timing and reload behavior were not tested.

## Collection and provenance

The evidence directory contains full command responses, four original CLI messages, save responses and a manifest. Configuration files retain content from the version header through `end`, with UTF-8/LF normalization. No credential lines were found in the published captures; login credentials were not recorded.

The local read-only collector is `collect_lab20.py` in the CCIE workspace; it depends on `collect_lab19.py` and `lab18_console_base.py`. It has no save option and accepts `--host` and `--only`. Collection errors must not be interpreted as successful backups.

[Portuguese quick review in Notion](https://app.notion.com/p/42401f76d9288154b340d9775e783a8c)
