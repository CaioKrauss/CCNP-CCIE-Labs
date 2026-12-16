# LAB 22 — BGP RTBH

## What I could verify

I wanted to see what happened to one /32 when I triggered RTBH. I followed the blackhole community to XR2, checked the discard adjacency in CEF and then looked at the route again after withdrawal.

By the time I saved the four EVE-NG configurations on **29 November 2026 at 22:35 in São Paulo** (30 November UTC), the trigger had already been withdrawn. I checked persistence on all four devices.

Historical user CLI proves that XR2 received **198.51.100.77/32**, AS path **65101**, from **1.1.1.1**, with community **65000:666**, marked the next hop discarded and installed a **Null0 CEF adjacency**. It also shows **Not advertised to any peer**, with **LAB21-R2-OUT** applied toward established peer 10.0.24.2.

I kept three CLI messages from the active test. I’m missing R1’s origination output, XR1’s receive and advertise views and XR2’s active `show route` output. I can verify what arrived on XR2 but can’t reconstruct every step in between.

## Real configuration and topology

| Device | Platform | BGP AS | Relevant peer |
|---|---|---|---|
| R1 | IOS 15.2 / 7200 lab node | 65101 | 10.0.13.2 (XR1) |
| XR1 | IOS XR 6.3.1 | 65000 | 10.0.13.1 and 2.2.2.2 |
| XR2 | IOS XR 6.3.1 | 65000 | 1.1.1.1 and 10.0.24.2 |
| R2 | IOS 15.2 / 7200 lab node | 65102 | 10.0.24.1 (XR2) |

[Collected configurations, CLI and save responses](evidencias/LAB21-RTBH-2026-11-29/)

R1 sends communities through its attached **LAB16-COMM** route-map. Sequence 5 matches LAB21-RTBH and sets decimal community **4259840666**, equal to **65000:666** (65000 × 65536 + 666). LAB21-RTBH-OUT exists but is not attached to the neighbor. The /24 branch retains decimal 4266459336 (65101:200).

XR1 currently accepts R1 routes with PASS-ALL and uses next-hop-self toward XR2. Existing RR, ADD-PATH, SR-TE and VPN configuration remains in the real snapshot; this is not a minimal RTBH template.

XR2 has the following real policies, still attached:
```text
route-policy LAB21-RTBH-IN
  if community matches-any (65000:666) then
    set next-hop discard
  else
    pass
  endif
end-policy
route-policy LAB21-R2-OUT
  if destination in (198.51.100.77/32) then
    drop
  else
    pass
  endif
end-policy
```

LAB21-RTBH-IN is inbound from 1.1.1.1; LAB21-R2-OUT is outbound toward 10.0.24.2. They are preserved as verified lab configuration, **not detached reference-only policies**. The inbound match is community-wide; the outbound filter matches only the tested /32. Review those scopes before any future exercise.

## Withdrawal and recovery

The historical withdrawal output shows the /32 absent from XR2 BGP, RIB and exact-prefix CEF. The live collection independently reconfirmed this state. R2's exact /32 BGP lookup also returns Network not in table; this current observation is after withdrawal, not an independent active-trigger filter test.

XR2 retains 198.51.100.0/24 via BGP AS65000, distance 20, tag 65102, next-hop **10.0.24.2**. Its CEF resolves through **GigabitEthernet0/0/0/1**. The /24 has two BGP paths; R2's external path is best with local preference 200, while the R1 path has local preference 100.

R1's complete running-config contains neither the /32 network statement nor its Null0 static route. The /24 network and /24 Null0 static remain on R1 and R2 to originate the aggregate lab prefix. This establishes routing/CEF recovery, not end-to-end host reachability.

## Persistence

- XR1 and XR2: reviewed running equals the captured snapshot; exclusive candidate verified empty; commit returned **No configuration changes to commit**; running unchanged afterward. No new commit ID was created.
- R1 and R2: **write memory** returned **[OK]**; captured startup equals reviewed running after saving; running unchanged.
- Full raw command responses and final startup files are included. collection-manifest.json describes the initial read-only stage; persistence-verification.json records the subsequent verified save stage.

## Temporary configuration and remaining work

- R1 is back in AS65101; the previous LAB 21 AS65000 and static workaround for 2.2.2.2 are absent from this running-config.
- XR1 OL bit is now 0 in the live IS-IS database, unlike LAB 21. The cause of the previous OL=1 was not investigated here.
- LAB 22 prefix-list and route-map branches remain on R1; LAB 22 policies remain active on XR2. Prior lab features also remain.
- Direct original R1/XR1 active-trigger CLI and XR2 active RIB CLI remain missing. Recover original logs, or perform a separately identified controlled replay if full direct evidence is required.
- No reload or data-plane traffic test was performed.

## Evidence provenance

Files named *-running.cfg and *-startup.cfg are extracted from complete real CLI outputs, without invented configuration. JSON transcripts retain commands and responses. historical-user-cli.json includes only my original messages from conversation 6afbb8c6-3b30-83e8-ab14-6be459107b14, with message IDs; assistant conclusions are excluded. Local hashes are retained in the collection manifest.

I saved the withdrawal checks because the /24 was supposed to keep working once I removed the /32. Looking up only the host address would have made that distinction easy to miss.
