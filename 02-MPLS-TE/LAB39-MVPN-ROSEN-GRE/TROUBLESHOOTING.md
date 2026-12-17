# Why did one multicast echo produce two replies?

I started with a working Default MDT. The question was whether R2 received two requests or whether I was seeing duplicate replies somewhere on the way back. All times below are UTC on 17 December 2026. I use the router timestamps for commits and the times I shared the CLI for untimed IOS excerpts.

## 1. I established a baseline · 04:47–04:52

The [XR1](outputs/XR1.txt) and [XR2](outputs/XR2.txt) histories place the initial changes at 04:47:05 and 04:47:24. I checked the provider PIM neighbors, then the two CE neighbors and the virtual peer over `mdtLAB39-MVPN`. [R2](outputs/R2.txt) had an IGMP membership on Loopback39. R1's unicast ping passed 5/5.

The first multicast excerpt already showed two responses to each of requests 0 and 1. I repeated the test with a longer count. The same pattern appeared across several sequence numbers. I kept the partial console output in [R1.txt](outputs/R1.txt) without converting the requested repeat count into a success rate.

By 04:52 I could see the (S,G) SPT state in XR2's PIM topology and the T bit on R2. The source entry pointed upstream to XR2 and forwarded toward Loopback39. The first R2 sample showed eight received and eight forwarded.

## 2. I counted requests at the receiver · 04:53

I took a reading on R2, sent a single multicast echo from R1 and read the same group again. I mistyped the second count command by pasting it twice. The corrected command and both valid samples are in [R2.txt](outputs/R2.txt).

| R2 counter | Before | After | Change |
| --- | ---: | ---: | ---: |
| Packets received | 14 | 16 | +2 |
| Packets forwarded | 14 | 16 | +2 |
| Source RPF failures | 0 | 0 | 0 |
| Other source drops | 0 | 0 | 0 |

R2 counted two packets for the isolated test. That moved my investigation to the request path. The explicit single-echo CLI shown in step 4 came from a later capture run.

## 3. I compared both forwarding contexts · 04:54

I ran `show mfib vrf LAB39-MVPN route` and `show mfib route`. The CLI defines the triplet as **packets in / packets out / bytes out**.

| XR1 entry | SW forwarding | SW failures (RPF / TTL / empty Olist / encap rate limit / other) |
| --- | --- | --- |
| Customer (10.39.1.1, 239.39.1.1) | `19/19/1900` | `0/0/0/0/0` |
| Provider (1.1.1.1, 239.39.0.1) | `17/34/3628` | `0/0/0/0/0` |

The [provider entry](outputs/XR1.txt) carried the MDT encapsulation flag and showed the same 17/34/3628 under replication. The customer entry showed one packet out per packet in. That contrast made XR1's MDT processing worth investigating. The counters cover different trees and sampling windows. I can't match each provider packet to one customer echo or derive the GRE overhead from these totals.

The [XR2 output](outputs/XR2.txt) showed MDT decapsulation on the provider entry. Its customer MRIB accepted traffic from the MDT and forwarded toward the receiver. The RPF checks agreed with that direction.

## 4. I compared the two requests on the wire · 04:56–05:00

```text
R1#ping 239.39.1.1 source 10.39.1.1 repeat 1
Type escape sequence to abort.
Sending 1, 100-byte ICMP Echos to 239.39.1.1, timeout is 2 seconds:
Packet sent with a source address of 10.39.1.1

Reply to request 0 from 10.39.2.2, 28 ms
Reply to request 0 from 10.39.2.2, 28 ms
```

![Wireshark shows two Echo Requests](captures/01-echo-pair.png)

Both requests carried ICMP ID `0x0003` and sequence 0. At first I was looking at the outer TTL, which read **255**. Expanding the inner IPv4 header changed my interpretation.

| Customer IPv4 field | First copy | Second copy |
| --- | --- | --- |
| Identification | 0x000f | 0x000f |
| Total length | 100 bytes | 100 bytes |
| TTL | 254 | 253 |
| Header checksum | 0xc139 | 0xc239 |

The inner TTL dropped by one and the checksum increased by 0x0100. That fits an extra IPv4 forwarding step on one copy. A byte-for-byte Ethernet duplicate would preserve the inner TTL. The [five original images](captures/README.md) show the two requests and the GRE envelope, including the 124 − 100 = 24 byte overhead.

## 5. I took multicast off the secondary link · 05:00–05:01

I wanted to know whether the two physical paths were necessary for the duplication. I disabled only IPv4 multicast on Gi0/0/0/2 on both PEs. I left the interfaces and unicast routing up. These are the historical changes, already reversed.

```cisco
configure
multicast-routing
 address-family ipv4
  interface GigabitEthernet0/0/0/2
   no enable
commit
```

The [repeat 5 excerpt](outputs/R1.txt) shared at 05:01:05 still showed two replies for request 0 at 88 ms and two for request 1 at 136 ms. That weakened my parallel-link explanation. Only those first two sequences are visible in the excerpt.

### How I restored both PEs

```cisco
configure
multicast-routing
 address-family ipv4
  interface GigabitEthernet0/0/0/2
   enable
commit
```

| PE | Disable commit | Restore commit |
| --- | --- | --- |
| [XR1](outputs/XR1.txt) | 1000000094 · 05:00:20 | 1000000095 · 05:01:22 |
| [XR2](outputs/XR2.txt) | 1000000075 · 05:00:23 | 1000000076 · 05:01:24 |

Both running configurations show `enable` again. The later PIM outputs show the secondary adjacency back on both ends.

## 6. What I could verify afterward · 05:03–05:05

R2's later group counters were 26 received and 26 forwarded. I kept that snapshot separate from the 14 → 16 experiment. On R1 the later IOS counters showed `Other: 1/1/0` on the RP tree and `Other: 4/2/0` on the source entry. Those include local RPF failures. I cannot tie them to the isolated probe. The zero-failure result applies to the sampled XR1 MFIB entries and the R2 count comparison.

## Where I stopped

My working hypothesis is that one copy recirculated during Default MDT processing on XR1. The MFIB asymmetry and the extra inner TTL decrement fit that explanation. They don't locate the extra forwarding step conclusively. I have no confirmed XRv 6.3.1 defect.

I would next capture the same isolated echo at the XR1 customer ingress, the provider egress and the XR2 customer egress at the same time. The first point showing both copies would narrow the search. A separate Data MDT experiment is still pending.

[Return to LAB 39](README.md)
