# Historical CLI excerpts — LAB 24

Source: user-supplied CLI in [BGP LU analysis](https://chatgpt.com/c/6b0cfba6-73f0-83e8-8e61-fbdb3779000b). These are selected excerpts, not a complete raw chat export. Omitted prompts, repeated blank lines and banners do not indicate additional tests. The live collection is separate in `evidence/`.

## Option A — source VRF error and successful tests

```text
RP/0/0/CPU0:XR2#ping vrf INTER-AS-LAB 192.0.2.1 source 2.2.2.2
Tue Dec  1 01:58:32.553 UTC
%% Invalid source address

RP/0/0/CPU0:XR2#ping vrf INTER-AS-LAB 192.0.2.1 source lo0
Tue Dec  1 01:58:47.272 UTC
%% Invalid source address

RP/0/0/CPU0:XR2#show route vrf INTER-AS-LAB
Tue Dec  1 01:59:50.528 UTC
B    10.124.0.0/30 [200/0] via 1.1.1.1 (nexthop in vrf default), 00:02:53
B    192.0.2.1/32 [200/0] via 1.1.1.1 (nexthop in vrf default), 00:02:53
B    192.0.2.2/32 [200/0] via 1.1.1.1 (nexthop in vrf default), 00:02:53
L    192.0.2.3/32 is directly connected, 00:00:05, Loopback124

RP/0/0/CPU0:XR2#ping vrf INTER-AS-LAB 192.0.2.1 source 192.0.2.3
Tue Dec  1 01:59:50.598 UTC
Type escape sequence to abort.
Sending 5, 100-byte ICMP Echos to 192.0.2.1, timeout is 2 seconds:
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 9/11/19 ms

RP/0/0/CPU0:XR2#ping vrf INTER-AS-LAB 192.0.2.2 source 192.0.2.3
Tue Dec  1 01:59:51.098 UTC
Type escape sequence to abort.
Sending 5, 100-byte ICMP Echos to 192.0.2.2, timeout is 2 seconds:
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 1/2/9 ms
```

## Missing policy despite Established BGP

```text
RP/0/0/CPU0:XR2#show running-config route-policy PASS-ALL
Tue Dec  1 01:56:22.912 UTC
% No such configuration item(s)

RP/0/0/CPU0:XR2#show bgp neighbors 1.1.1.1
Tue Dec  1 01:56:23.822 UTC
BGP neighbor is 1.1.1.1
 Remote AS 65000, local AS 65000, internal link
 Remote router ID 1.1.1.1
  BGP state = Established, up for 00:41:01
```

The same neighbor output listed PASS-ALL in/out under VPNv4 with zero accepted prefixes. At01:57:20.388 the VPNv4 table contained:

```text
Route Distinguisher: 65000:124
*>i10.124.0.0/30      1.1.1.1                  0    100      0 ?
*>i192.0.2.1/32       1.1.1.1                  0    100      0 65101 i
*>i192.0.2.2/32       1.1.1.1                  0    100      0 ?
Route Distinguisher: 65000:125 (default for vrf INTER-AS-LAB)
*>i10.124.0.0/30      1.1.1.1                  0    100      0 ?
*>i192.0.2.1/32       1.1.1.1                  0    100      0 65101 i
*>i192.0.2.2/32       1.1.1.1                  0    100      0 ?
```

## Option B — successful tests after two recursion fixes

```text
RP/0/0/CPU0:XR2#ping vrf INTER-AS-LAB 192.0.2.1 source 192.0.2.3 count 5
Tue Dec  1 02:23:10.992 UTC
Success rate is 100 percent (5/5), round-trip min/avg/max = 9/9/9 ms

R1#ping vrf INTER-AS-LAB 192.0.2.3 source 192.0.2.1
Success rate is 100 percent (5/5), round-trip min/avg/max = 52/55/60 ms
```

The corresponding historical LFIB values (tabulated from CLI, not a verbatim table) were:

| Router/time | Entry | Bytes |
|---|---|---|
| R1 | Local23, 192.0.2.1/32 in INTER-AS-LAB |1000 |
| XR1 /02:24:32 |24018→23, RD65101:124:192.0.2.1/32, Gi0/0/0/1,10.0.13.1 |32240 |
| XR1 /02:24:32 |24019 Pop,10.0.13.1/32 |37510 |
| XR1 /02:24:32 |24017→24011, RD65000:125:192.0.2.3/32,2.2.2.2 |130076 |

## Option C — before and after transport recovery

XR1 `show cef 3.3.3.3/32 detail`,02:49:09.745UTC, selected lines:

```text
 Extensions: context-label:16003
   via 10.0.13.1/32, 4 dependencies, recursive, bgp-ext [flags 0x6020]
    next hop 10.0.13.1/32 via 10.0.13.1/32
     local label 16003
     next hop 10.0.13.1/32 Gi0/0/0/1    labels imposed {ImplNull None}
```

After the proposed removal of R1's experimental BGP network statement:

```text
RP/0/0/CPU0:XR1#show route 3.3.3.3/32
Tue Dec  1 02:49:44.123 UTC

Routing entry for 3.3.3.3/32
  Known via "isis CORE", distance 115, metric 10, labeled SR(SRMS), type level-2
  Installed Dec  1 02:49:36.693 for 00:00:07
  Routing Descriptor Blocks
    10.0.13.1, from 3.3.3.3, via GigabitEthernet0/0/0/1
      Route metric is 10
  No advertising protos.

R2#ping vrf OPTION-C 192.0.2.11 source 192.0.2.22
Type escape sequence to abort.
Sending 5, 100-byte ICMP Echos to 192.0.2.11, timeout is 2 seconds:
Packet sent with a source address of 192.0.2.22
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 40/51/56 ms

R1#ping vrf OPTION-C 192.0.2.22 source 192.0.2.11
Type escape sequence to abort.
Sending 5, 100-byte ICMP Echos to 192.0.2.22, timeout is 2 seconds:
Packet sent with a source address of 192.0.2.11
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 48/55/60 ms
```

## XR1 final historical LFIB

`show mpls forwarding`,02:49:44.813UTC. This table preserves the values transcribed in the first Notion draft. Counters differ from the earlier B snapshot; do not treat them as one monotonic measurement or calculate a per-flow delta across these snapshots. `(!)` is retained as printed; no unsupported meaning is assigned without the relevant platform legend.

| Local | Outgoing | Prefix / ID | Interface / next-hop | Bytes |
|---|---|---|---|---|
|16002 |Pop |SR Pfx(idx2) |Gi0/0/0/0→10.0.12.2; Gi0/0/0/2→10.0.12.6(!) |0;0 |
|16003 |Pop |SR Pfx(idx3) |Gi0/0/0/1→10.0.13.1 |101 |
|16004 |16004 |SR Pfx(idx4) |Gi0/0/0/0→10.0.12.2; Gi0/0/0/2→10.0.12.6(!) |0;0 |
|24000 |Pop |SR Adj(idx1) |Gi0/0/0/1→10.0.13.1 |0 |
|24001 |Pop |SR Adj(idx3) |Gi0/0/0/1→10.0.13.1 |0 |
|24002 |Pop |SR Adj(idx1) |Gi0/0/0/2→10.0.12.6 |0 |
|24003 |Pop |SR Adj(idx3) |Gi0/0/0/2→10.0.12.6 |0 |
|24004 |Pop |SR Adj(idx1) |Gi0/0/0/0→10.0.12.2; Gi0/0/0/2→10.0.12.6(!) |0;0 |
|24005 |Pop |SR Adj(idx3) |Gi0/0/0/0→10.0.12.2 |0 |
|24006 |Pop |3.3.3.3/32 |Gi0/0/0/1→10.0.13.1 |0 |
|24007 |Unlabelled |10.0.24.0/30 |Gi0/0/0/0→10.0.12.2; Gi0/0/0/2→10.0.12.6(!) |0;0 |
|24008 |Pop |2.2.2.2/32 |Gi0/0/0/0→10.0.12.2; Gi0/0/0/2→10.0.12.6(!) |17477;0 |
|24009 |16004 |4.4.4.4/32 |Gi0/0/0/0→10.0.12.2; Gi0/0/0/2→10.0.12.6(!) |4245;0 |
|24011 |Pop |No ID |SRTE-XR2, point2point |0 |
|24013 |Aggregate |SRTE-LAB: Per-VRF Aggr[V] |SRTE-LAB |0 |
|24014 |24010 |65000:2:172.20.200.2/32 |2.2.2.2 |0 |
|24015 |Aggregate |INTER-AS-LAB: Per-VRF Aggr[V] |INTER-AS-LAB |520 |
|24017 |24011 |65000:125:192.0.2.3/32 |2.2.2.2 |4196 |
|24018 |23 |65101:124:192.0.2.1/32 |Gi0/0/0/1→10.0.13.1 |0 |
|24019 |Pop |10.0.13.1/32 |Gi0/0/0/1→10.0.13.1 |11566 |
|24020 |30 |65102:124:192.0.2.4/32 |Gi0/0/0/1→10.0.13.1 |0 |
