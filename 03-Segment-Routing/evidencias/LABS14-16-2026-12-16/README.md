# LABs 14–16 | Returning to the two-link XR core

I revisited the running topology on **16 December 2026**, around 03:40–03:52 São Paulo time (UTC−03). I wanted to see which parts of my November experiments I could still reproduce after the later labs.

## LAB 14 — SR Traffic Engineering

I started with the two links. Both IS-IS adjacencies were up. Pings between 1.1.1.1 and 2.2.2.2 passed 5/5 each way. I got the same result between 10.0.12.5 and 10.0.12.6 on the alternate link.

On [XR1](outputs/XR1.txt), SRTE-XR2 was up with Color 100, endpoint 2.2.2.2 and binding SID 24012. LINK-ALTERNATIVO used adjacency SID 24004 through Gi0/0/0/2 toward 10.0.12.6. I then tried the original destinations.

| Table | Source | Destination | Replies |
| --- | --- | --- | --- |
| Global | 1.1.1.1 | 172.20.2.1 | 0/20 |
| SRTE-LAB | 172.20.200.1 | 172.20.200.2 | 0/20 |

The first thing I checked was whether XR1 had anything to steer. Both lookups missed in BGP and CEF. On [XR2](outputs/XR2.txt), both /32s were present locally, but neither appeared in its corresponding BGP table or in the routes advertised to XR1. Label 24004 stayed at zero bytes across the tests. I could verify the policy and the alternate link independently. I could not demonstrate traffic steering.

[XR2's history](history/XR2.txt) shows the original network statement in commit 1000000005 and connected redistribution under SRTE-LAB in 1000000006. Both are absent from the corresponding address families in the [current configuration](configs/XR2.cfg). I could not pin down when that changed. [XR1's history](history/XR1.txt) records the segment list and the inbound color policies.

### Retest — the VPN ping worked over the primary link

I narrowed the retest to Loopback200 in SRTE-LAB. I used an exact network statement on XR2 instead of redistributing every connected route. I left the global /32 alone because the other labs share the global BGP table.

| Trial | What I changed on XR2 | What I saw on XR1 |
| --- | --- | --- |
| [1](trials/1/XR2.txt) | I exited the trial too early. IOS XR immediately rolled it back. | [0/20 after rollback](trials/1/XR1.txt). I excluded this run from the active tests. |
| [2](trials/2/XR2.txt) | I kept the /32 active. XR2 selected it locally and reported no advertisement at the time of inspection. | [0/20](trials/2/XR1.txt). CEF still had no entry after the ping. |
| [3](trials/3/XR2.txt) | I added the historical per-VRF label mode alongside the /32. | [3/20](trials/3/XR1.txt). CEF lacked the route before the ping and had it afterward. |
| [4](trials/4/XR2.txt) | I repeated the same two commands and checked the VPNv4 advertisement to 1.1.1.1. | [20/20](trials/4/XR1.txt) from 172.20.200.1 to 172.20.200.2. RTT min/avg/max was 1/3/9 ms. |

The third trial's route was still visible on XR1 when I started the fourth. This is a reachability test with a populated CEF entry. I cannot isolate the effect of label mode from BGP timing.

XR1 received Color 100, RT 65000:100 and VPN label 24017. Before and after the successful ping, CEF resolved through 10.0.12.2 on Gi0/0/0/0 with labels {ImplNull 24017}. Both 24012 and 24004 stayed at zero bytes. The VPN worked over the primary path. I did not demonstrate steering over Gi0/0/0/2.

I used commit confirmed for each trial and triggered rollback with abort. After the last rollback, XR1 reported zero available paths and the prefix disappeared from CEF. At 03:51:54 UTC−03 I compared both sanitized XR running configurations with the baseline. They matched apart from the last-change header. The trial commits remain in XR2's history.

## LAB 15 — IS-IS fast reroute

I followed 2.2.2.2/32 from the IS-IS repair calculation through the RIB and CEF on XR1. The primary next hop was 10.0.12.2 on Gi0/0/0/0 (metric 10). The backup was 10.0.12.6 on Gi0/0/0/2 (metric 100). Commit 1000000013 enabled per-prefix TI-LFA, but the installed repair for this prefix was explicitly **Local-LFA**. I left both links up, so I have no new failover loss or convergence measurement.

## LAB 16 — BFD and IS-IS

I found the changes on both routers. Each applied a 300 ms minimum interval, multiplier 3 and IPv4 fast detection under IS-IS on both links, then removed those settings a few minutes later.

| Router | Enabled on 17 Nov 2026 UTC | Removed on 17 Nov 2026 UTC |
| --- | --- | --- |
| XR1 | 04:56:10 · 1000000016 | 05:02:33 · 1000000017 |
| XR2 | 04:56:24 · 1000000007 | 05:02:29 · 1000000008 |

Today both interfaces on each XR reported IPv4 BFD disabled. The session queries returned no entries. The commits establish what I configured and removed. They cannot tell me whether the sessions came up during that interval.

## Reading the files

- [R1](configs/R1.cfg), [R2](configs/R2.cfg), [XR1](configs/XR1.cfg) and [XR2](configs/XR2.cfg) are sanitized running configurations from December. They include later labs. I used terminal length 0, compared two reads per device and checked the hostname and end marker. [R1](outputs/R1.txt) and [R2](outputs/R2.txt) both reported privilege level 15.
- The output files include local capture timestamps. The XR clock uses UTC. I kept the rejected IS-IS interface command for context and repeated it without the unsupported detail keyword.
- The history files contain selected show configuration commit changes responses. Match each ID to the commit list in the same router's output. The timestamp above each diff records when I retrieved it. These excerpts are not complete November backups.
- I collected the baseline before the trials. Only XR2 received temporary changes within SRTE-LAB. I did not touch global BGP, enable BFD, interrupt links or reload any device.
