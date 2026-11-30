# LAB 23 — Original CLI recovered from the conversations

Session: 2026-11-30 (America/Sao_Paulo). Device UTC timestamps are preserved. These are user-pasted historical outputs, not a new device collection. Earlier and later states must not be merged into one snapshot.

## Source message 0a3b64aa-6946-4c30-8df9-fc5ff1fe5a51

[Próximo lab SR TE](https://chatgpt.com/c/6afbb8c6-3b30-83e8-ab14-6be459107b14)

```text
R1#show ip bgp labels
   Network          Next Hop      In label/Out label
   172.20.2.1/32    10.0.13.2       nolabel/nolabel
   198.51.100.0     10.0.13.2       nolabel/nolabel
                    0.0.0.0         nolabel/nolabel
   203.0.113.23/32  0.0.0.0         nolabel/nolabel

R1#show ip bgp neighbors 10.0.13.2 advertised-routes
BGP table version is 10, local router ID is 3.3.3.3
Status codes: s suppressed, d damped, h history, * valid, > best, i - internal, 
              r RIB-failure, S Stale, m multipath, b backup-path, f RT-Filter, 
              x best-external, a additional-path, c RIB-compressed, 
Origin codes: i - IGP, e - EGP, ? - incomplete
RPKI validation codes: V valid, I invalid, N Not found

     Network          Next Hop            Metric LocPrf Weight Path
 *>  198.51.100.0     0.0.0.0                  0         32768 i
 *>  203.0.113.23/32  0.0.0.0                  0         32768 i

Total number of prefixes 2 
R1#show route-map LAB16-COMM
route-map LAB16-COMM, permit, sequence 5
  Match clauses:
    ip address prefix-lists: LAB21-RTBH 
  Set clauses:
    community 4259840666 additive
  Policy routing matches: 0 packets, 0 bytes
route-map LAB16-COMM, permit, sequence 10
  Match clauses:
    ip address prefix-lists: LAB16-PFX 
  Set clauses:
    community 4266459336 additive
  Policy routing matches: 0 packets, 0 bytes
route-map LAB16-COMM, permit, sequence 20
  Match clauses:
  Set clauses:
  Policy routing matches: 0 packets, 0 bytes
R1#

RP/0/0/CPU0:XR1#show bgp ipv4 labeled-unicast neighbors 10.0.13.1 routes
Mon Nov 30 04:23:37.536 UTC
RP/0/0/CPU0:XR1#
```

## Source message a101bab3-efd9-477a-ba5b-446dd848d94f

[Próximo lab SR TE](https://chatgpt.com/c/6afbb8c6-3b30-83e8-ab14-6be459107b14)

```text
RP/0/0/CPU0:XR1#show bgp ipv4 labeled-unicast 203.0.113.24/32 detail
Mon Nov 30 04:25:03.260 UTC
BGP routing table entry for 203.0.113.24/32
Versions:
  Process           bRIB/RIB  SendTblVer
  Speaker                 22          22
    Local Label: 3 (with rewrite); 
    Flags: 0x01300028+0x00000000; 
Last Modified: Nov 30 04:24:41.408 for 00:00:21
Paths: (1 available, best #1)
  Not advertised to any peer
  Path #1: Received by speaker 0
  Flags: 0x40000000090401a3, import: 0x20
  Not advertised to any peer
  Local
    0.0.0.0 from 0.0.0.0 (1.1.1.1)
      Origin IGP, metric 0, localpref 100, weight 32768, valid, local, best, group-best
      Received Path ID 0, Local Path ID 0, version 22
RP/0/0/CPU0:XR1#show bgp ipv4 labeled-unicast neighbors 10.0.13.1 advertised-routes
Mon Nov 30 04:25:03.550 UTC
RP/0/0/CPU0:XR1#

R1#show ip bgp labels
   Network          Next Hop      In label/Out label
   172.20.2.1/32    10.0.13.2       nolabel/nolabel
   198.51.100.0     10.0.13.2       nolabel/nolabel
                    0.0.0.0         nolabel/nolabel
   203.0.113.23/32  0.0.0.0         nolabel/nolabel
```

## Source message cab62bfb-ec63-4df5-b1dc-8f4dc8fe1108

[Próximo lab SR TE](https://chatgpt.com/c/6afbb8c6-3b30-83e8-ab14-6be459107b14)

```text
R1#show ip bgp 203.0.113.24
BGP routing table entry for 203.0.113.24/32, version 12
Paths: (1 available, best #1, table default)
Flag: 0x1820
  Not advertised to any peer
  Refresh Epoch 1
  65000
    10.0.13.2 from 10.0.13.2 (1.1.1.1)
      Origin IGP, metric 0, localpref 100, valid, external, best
      mpls labels in/out nolabel/imp-null
      rx pathid: 0, tx pathid: 0x0
R1#
```

## Source message 4c2e4d60-5dba-4232-975e-9891a389c981

[Próximo lab SR TE](https://chatgpt.com/c/6afbb8c6-3b30-83e8-ab14-6be459107b14)

```text
RP/0/0/CPU0:XR1#
RP/0/0/CPU0:XR1#
RP/0/0/CPU0:XR1#
RP/0/0/CPU0:XR1#show bgp ipv4 unicast neighbors 10.0.13.1 advertised-routes
Mon Nov 30 04:26:00.087 UTC
Network            Next Hop        From            AS Path
172.20.2.1/32      10.0.13.2       2.2.2.2         65000i
198.51.100.0/24    10.0.13.2       2.2.2.2         65000 65102i
203.0.113.24/32    10.0.13.2       Local           65000i

Processed 3 prefixes, 3 paths
RP/0/0/CPU0:XR1#show bgp neighbors 10.0.13.1
Mon Nov 30 04:26:00.477 UTC

BGP neighbor is 10.0.13.1
 Remote AS 65101, local AS 65000, external link
 Remote router ID 3.3.3.3
  BGP state = Established, up for 00:13:26
  NSR State: None
  Last read 00:00:04, Last read before reset 00:13:38
  Hold time is 180, keepalive interval is 60 seconds
  Configured hold time: 180, keepalive: 60, min acceptable hold time: 3
  Last write 00:00:23, attempted 64, written 64
  Second last write 00:00:23, attempted 74, written 74
  Last write before reset 00:13:38, attempted 96, written 96
  Second last write before reset 00:14:31, attempted 19, written 19
  Last write pulse rcvd  Nov 30 04:25:56.127 last full not set pulse count 204
  Last write pulse rcvd before reset 00:13:38
  Socket not armed for io, armed for read, armed for write
  Last write thread event before reset 00:13:38, second last 00:13:38
  Last KA expiry before reset 00:00:00, second last 00:00:00
  Last KA error before reset 00:00:00, KA not sent 00:00:00
  Last KA start before reset 00:00:00, second last 00:00:00
  Precedence: internet
  Non-stop routing is enabled
  Enforcing first AS is enabled
  Multi-protocol capability received
  Neighbor capabilities:
    Route refresh: advertised (old + new) and received (old + new)
    4-byte AS: advertised and received
    Address family IPv4 Unicast: advertised and received
    Address family IPv4 Labeled-unicast: advertised and received
  Received 99 messages, 0 notifications, 0 in queue
  Sent 118 messages, 0 notifications, 0 in queue
  Minimum time between advertisement runs is 30 secs
  Inbound message logging enabled, 3 messages buffered
  Outbound message logging enabled, 3 messages buffered

 For Address Family: IPv4 Unicast
  BGP neighbor version 22
  Update group: 0.1 Filter-group: 0.5  No Refresh request being processed
    Extended Nexthop Encoding: advertised
  Route refresh request: received 0, sent 0
  Policy for incoming advertisements is PASS-ALL
  Policy for outgoing advertisements is PASS-ALL
  2 accepted prefixes, 1 are bestpaths
  Exact no. of prefixes denied : 0.
  Cumulative no. of prefixes denied: 0. 
  Prefix advertised 3, suppressed 0, withdrawn 0
  Maximum prefixes allowed 1048576
  Threshold for warning message 75%, restart interval 0 min
  An EoR was received during read-only mode
  Last ack version 20, Last synced ack version 0
  Outstanding version objects: current 1, max 2
  Additional-paths operation: None
  Advertise routes with local-label via Unicast SAFI

 For Address Family: IPv4 Labeled-unicast
  BGP neighbor version 22
  Update group: 0.2 Filter-group: 0.4  No Refresh request being processed
  Route refresh request: received 0, sent 0
  Policy for incoming advertisements is PASS-ALL
  Policy for outgoing advertisements is PASS-ALL
  0 accepted prefixes, 0 are bestpaths
  Exact no. of prefixes denied : 0.
  Cumulative no. of prefixes denied: 0. 
  Prefix advertised 1, suppressed 0, withdrawn 0
  Maximum prefixes allowed 131072
  Threshold for warning message 75%, restart interval 0 min
  An EoR was not received during read-only mode
  Last ack version 20, Last synced ack version 0
  Outstanding version objects: current 1, max 1
  Additional-paths operation: None

  Connections established 3; dropped 2
  Local host: 10.0.13.2, Local port: 179, IF Handle: 0x00000060
  Foreign host: 10.0.13.1, Foreign port: 59942
  Last reset 00:13:38, due to Peer closing down the session
  Peer reset reason: Remote closed the session (Function not implemented)
RP/0/0/CPU0:XR1#
```

## Source message ea776d10-1f2b-42e4-8359-60d71941014b

[Próximo lab SR TE](https://chatgpt.com/c/6afbb8c6-3b30-83e8-ab14-6be459107b14)

```text
RP/0/0/CPU0:XR2#show bgp neighbors 1.1.1.1
Mon Nov 30 04:27:15.931 UTC

BGP neighbor is 1.1.1.1
 Remote AS 65000, local AS 65000, internal link
 Remote router ID 1.1.1.1
  BGP state = Established, up for 00:33:57
  NSR State: None
  Last read 00:00:38, Last read before reset 00:35:03
  Hold time is 180, keepalive interval is 60 seconds
  Configured hold time: 180, keepalive: 60, min acceptable hold time: 3
  Last write 00:00:51, attempted 19, written 19
  Second last write 00:01:51, attempted 19, written 19
  Last write before reset 00:35:06, attempted 19, written 19
  Second last write before reset 00:36:06, attempted 19, written 19
  Last write pulse rcvd  Nov 30 04:26:37.424 last full not set pulse count 228
  Last write pulse rcvd before reset 00:35:03
  Socket not armed for io, armed for read, armed for write
  Last write thread event before reset 00:34:53, second last 00:34:54
  Last KA expiry before reset 00:35:06, second last 00:36:06
  Last KA error before reset 00:00:00, KA not sent 00:00:00
  Last KA start before reset 00:35:06, second last 00:36:06
  Precedence: internet
  Non-stop routing is enabled
  Multi-protocol capability received
  Neighbor capabilities:
    Route refresh: advertised (old + new) and received (old + new)
    4-byte AS: advertised and received
    Address family IPv4 Unicast: advertised and received
    Address family VPNv4 Unicast: advertised and received
    Address family IPv4 Flowspec: advertised and received
  Received 126 messages, 0 notifications, 0 in queue
  Sent 117 messages, 0 notifications, 0 in queue
  Minimum time between advertisement runs is 0 secs
  Inbound message logging enabled, 3 messages buffered
  Outbound message logging enabled, 3 messages buffered

 For Address Family: IPv4 Unicast
  BGP neighbor version 12
  Update group: 0.2 Filter-group: 0.3  No Refresh request being processed
  NEXT_HOP is always this router
  AF-dependent capabilities:
    Additional-paths Send: received
    Additional-paths Receive: advertised
    Extended Nexthop Encoding: advertised and received
  Route refresh request: received 0, sent 0
  Policy for incoming advertisements is LAB21-RTBH-IN
  Policy for outgoing advertisements is PASS-ALL
  3 accepted prefixes, 2 are bestpaths
  Exact no. of prefixes denied : 0.
  Cumulative no. of prefixes denied: 0. 
  Prefix advertised 2, suppressed 0, withdrawn 0
  Maximum prefixes allowed 1048576
  Threshold for warning message 75%, restart interval 0 min
  AIGP is enabled
  An EoR was received during read-only mode
  Last ack version 12, Last synced ack version 0
  Outstanding version objects: current 0, max 1
  Additional-paths operation: Receive
  Send Multicast Attributes
  Advertise routes with local-label via Unicast SAFI

 For Address Family: VPNv4 Unicast
  BGP neighbor version 13
  Update group: 0.2 Filter-group: 0.2  No Refresh request being processed
  Route refresh request: received 0, sent 0
  Policy for incoming advertisements is PASS-ALL
  Policy for outgoing advertisements is PASS-ALL
  1 accepted prefixes, 1 are bestpaths
  Exact no. of prefixes denied : 0.
  Cumulative no. of prefixes denied: 0. 
  Prefix advertised 1, suppressed 0, withdrawn 0
  Maximum prefixes allowed 2097152
  Threshold for warning message 75%, restart interval 0 min
  AIGP is enabled
  An EoR was received during read-only mode
  Last ack version 13, Last synced ack version 0
  Outstanding version objects: current 0, max 1
  Additional-paths operation: None
  Send Multicast Attributes

 For Address Family: IPv4 Flowspec
  BGP neighbor version 2
  Update group: 0.1 Filter-group: 0.1  No Refresh request being processed
  Community attribute sent to this neighbor
  GSHUT Community attribute sent to this neighbor
  Extended community attribute sent to this neighbor
  Route refresh request: received 0, sent 0
  Policy for incoming advertisements is PASS-ALL
  Policy for outgoing advertisements is LAB22-DROP-OUT
  1 accepted prefixes, 1 are bestpaths
  Exact no. of prefixes denied : 0.
  Cumulative no. of prefixes denied: 0. 
  Prefix advertised 0, suppressed 0, withdrawn 0
  Maximum prefixes allowed 1048576
  Threshold for warning message 75%, restart interval 0 min
  AIGP is enabled
  An EoR was received during read-only mode
  Last ack version 2, Last synced ack version 0
  Outstanding version objects: current 0, max 0
  Additional-paths operation: None
  Send Multicast Attributes

  Connections established 2; dropped 1
  Local host: 2.2.2.2, Local port: 56667, IF Handle: 0x00000000
  Foreign host: 1.1.1.1, Foreign port: 179
  Last reset 00:34:18, due to Peer closing down the session
  Peer reset reason: Remote closed the session (Connection timed out)
RP/0/0/CPU0:XR2#

RP/0/0/CPU0:XR1#
RP/0/0/CPU0:XR1#show bgp neighbors 2.2.2.2
Mon Nov 30 04:27:02.312 UTC

BGP neighbor is 2.2.2.2
 Remote AS 65000, local AS 65000, internal link
 Remote router ID 2.2.2.2
 Cluster ID 1.1.1.1
  BGP state = Established, up for 00:33:43
  NSR State: None
  Last read 00:00:37, Last read before reset 00:34:53
  Hold time is 180, keepalive interval is 60 seconds
  Configured hold time: 180, keepalive: 60, min acceptable hold time: 3
  Last write 00:00:25, attempted 19, written 19
  Second last write 00:01:25, attempted 66, written 66
  Last write before reset 00:34:50, attempted 19, written 19
  Second last write before reset 00:35:50, attempted 19, written 19
  Last write pulse rcvd  Nov 30 04:26:37.304 last full not set pulse count 227
  Last write pulse rcvd before reset 00:34:49
  Socket not armed for io, armed for read, armed for write
  Last write thread event before reset 00:34:49, second last 00:34:50
  Last KA expiry before reset 00:34:50, second last 00:35:50
  Last KA error before reset 00:00:00, KA not sent 00:00:00
  Last KA start before reset 00:34:50, second last 00:35:50
  Precedence: internet
  Non-stop routing is enabled
  Multi-protocol capability received
  Neighbor capabilities:
    Route refresh: advertised (old + new) and received (old + new)
    4-byte AS: advertised and received
    Address family IPv4 Unicast: advertised and received
    Address family VPNv4 Unicast: advertised and received
    Address family IPv4 Flowspec: advertised and received
  Received 117 messages, 0 notifications, 0 in queue
  Sent 126 messages, 0 notifications, 0 in queue
  Minimum time between advertisement runs is 0 secs
  Inbound message logging enabled, 3 messages buffered
  Outbound message logging enabled, 3 messages buffered

 For Address Family: IPv4 Unicast
  BGP neighbor version 22
  Update group: 0.3 Filter-group: 0.3  No Refresh request being processed
  Route-Reflector Client
  NEXT_HOP is always this router
  AF-dependent capabilities:
    Additional-paths Send: advertised
    Additional-paths Receive: received
    Extended Nexthop Encoding: advertised and received
  Route refresh request: received 0, sent 0
  Policy for incoming advertisements is IBGP-XR2-BASE
  Policy for outgoing advertisements is PASS-ALL
  2 accepted prefixes, 2 are bestpaths
  Exact no. of prefixes denied : 0.
  Cumulative no. of prefixes denied: 0. 
  Prefix advertised 7, suppressed 0, withdrawn 4
  Maximum prefixes allowed 1048576
  Threshold for warning message 75%, restart interval 0 min
  AIGP is enabled
  An EoR was received during read-only mode
  Last ack version 22, Last synced ack version 0
  Outstanding version objects: current 0, max 3
  Additional-paths operation: Send
  Send Multicast Attributes
  Advertise routes with local-label via Unicast SAFI

 For Address Family: VPNv4 Unicast
  BGP neighbor version 13
  Update group: 0.2 Filter-group: 0.2  No Refresh request being processed
  Route refresh request: received 0, sent 0
  Policy for incoming advertisements is SRTE-COLOR-VPN
  Policy for outgoing advertisements is PASS-ALL
  1 accepted prefixes, 1 are bestpaths
  Exact no. of prefixes denied : 0.
  Cumulative no. of prefixes denied: 0. 
  Prefix advertised 1, suppressed 0, withdrawn 0
  Maximum prefixes allowed 2097152
  Threshold for warning message 75%, restart interval 0 min
  AIGP is enabled
  An EoR was received during read-only mode
  Last ack version 13, Last synced ack version 0
  Outstanding version objects: current 0, max 1
  Additional-paths operation: None
  Send Multicast Attributes

 For Address Family: IPv4 Flowspec
  BGP neighbor version 3
  Update group: 0.1 Filter-group: 0.1  No Refresh request being processed
  Community attribute sent to this neighbor
  GSHUT Community attribute sent to this neighbor
  Extended community attribute sent to this neighbor
  Route refresh request: received 0, sent 0
  Policy for incoming advertisements is PASS-ALL
  Policy for outgoing advertisements is PASS-ALL
  0 accepted prefixes, 0 are bestpaths
  Exact no. of prefixes denied : 0.
  Cumulative no. of prefixes denied: 0. 
  Prefix advertised 1, suppressed 0, withdrawn 0
  Maximum prefixes allowed 1048576
  Threshold for warning message 75%, restart interval 0 min
  AIGP is enabled
  An EoR was received during read-only mode
  Last ack version 3, Last synced ack version 0
  Outstanding version objects: current 0, max 1
  Additional-paths operation: None
  Send Multicast Attributes

  Connections established 2; dropped 1
  Local host: 1.1.1.1, Local port: 179, IF Handle: 0x00000000
  Foreign host: 2.2.2.2, Foreign port: 56667
  Last reset 00:34:05, due to Address family activated
RP/0/0/CPU0:XR1#
```

## Source message 6882156f-e9c3-4f49-b97a-2592620dd240

[Análise BGP LU](https://chatgpt.com/c/6b0cfba6-73f0-83e8-8e61-fbdb3779000b)

```text
R2#show ip bgp 203.0.113.24
BGP routing table entry for 203.0.113.24/32, version 9
Paths: (1 available, best #1, table default)
  Not advertised to any peer
  Refresh Epoch 1
  65000
    10.0.24.1 from 10.0.24.1 (2.2.2.2)
      Origin IGP, localpref 100, valid, external, best
      rx pathid: 0, tx pathid: 0x0
R2#show ip route 203.0.113.24
Routing entry for 203.0.113.24/32
  Known via "bgp 65102", distance 20, metric 0
  Tag 65000, type external
  Last update from 10.0.24.1 00:02:50 ago
  Routing Descriptor Blocks:
  * 10.0.24.1, from 10.0.24.1, 00:02:50 ago
      Route metric is 0, traffic share count is 1
      AS Hops 1
      Route tag 65000
      MPLS label: none
R2#show ip cef 203.0.113.24 detail
203.0.113.24/32, epoch 0, flags rib only nolabel, rib defined all labels
  recursive via 10.0.24.1
    attached to FastEthernet0/0
R2#ping 203.0.113.24 source 4.4.4.4
Type escape sequence to abort.
Sending 5, 100-byte ICMP Echos to 203.0.113.24, timeout is 2 seconds:
Packet sent with a source address of 4.4.4.4 
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 36/46/56 ms
R2#
```

## Source message aea4877e-a046-48ee-8499-fdd03d253894

[Análise BGP LU](https://chatgpt.com/c/6b0cfba6-73f0-83e8-8e61-fbdb3779000b)

```text
R1#show running-config | section router bgp
router bgp 65101
 bgp log-neighbor-changes
 network 198.51.100.0
 network 203.0.113.23 mask 255.255.255.255
 neighbor 10.0.13.2 remote-as 65000
 neighbor 10.0.13.2 send-community
 neighbor 10.0.13.2 route-map LAB16-COMM out
 neighbor 10.0.13.2 send-label
R1#show ip route 203.0.113.24
Routing entry for 203.0.113.24/32
  Known via "bgp 65101", distance 20, metric 0
  Tag 65000, type external
  Last update from 10.0.13.2 00:07:20 ago
  Routing Descriptor Blocks:
  * 10.0.13.2, from 10.0.13.2, 00:07:20 ago
      Route metric is 0, traffic share count is 1
      AS Hops 1
      Route tag 65000
      MPLS label: implicit-null
R1#show ip bgp labels
   Network          Next Hop      In label/Out label
   172.20.2.1/32    10.0.13.2       nolabel/nolabel
   198.51.100.0     10.0.13.2       nolabel/nolabel
                    0.0.0.0         nolabel/nolabel
   203.0.113.23/32  0.0.0.0         nolabel/nolabel
   203.0.113.24/32  10.0.13.2       nolabel/imp-null

R1#
```

