# LAB 36 — Original CLI excerpts from user (2026-12-08 UTC)

The following extracts retain commands and key original output lines; where not all output is included, the excerpt is identified as truncated. This is chat-pasted primary evidence, not a live console capture.

## 1. Invalid Domain-ID and OSPF network-type mismatch

```text
RP/0/0/CPU0:XR1(config)#show configuration failed
Tue Dec  8 06:56:36.129 UTC
router ospf LAB36
 vrf LAB36-OSPF
  domain-id type 0105 value 1AF236
!!% Invalid domain id value: Verifier: Domain id value size is wrong

RP/0/0/CPU0:XR1#RP/0/0/CPU0:Dec  8 06:58:23.402 : ospf[1018]: %ROUTING-OSPF-4-NETWORK_TYPE_MISMATCH : Unexpected non-zero DR 10.36.13.1 in hello packet from GigabitEthernet0/0/0/1.360
```

## 2. R1–XR1 operational state (~07:00 UTC)

```text
R1#show ip ospf interface FastEthernet0/0.360
FastEthernet0/0.360 is up, line protocol is up
  Internet Address 10.36.13.1/30, Area 0, Attached via Network Statement
  Process ID 36, Router ID 3.3.3.36, Network Type POINT_TO_POINT, Cost: 1
  Timer intervals configured, Hello 10, Dead 40, Wait 40, Retransmit 5
  Neighbor Count is 1, Adjacent neighbor count is 1
    Adjacent with neighbor 1.1.1.36

R1#show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
1.1.1.36          0   FULL/  -        00:00:39    10.36.13.2      FastEthernet0/0.360

RP/0/0/CPU0:XR1#show ospf LAB36 vrf LAB36-OSPF interface GigabitEthernet0/0/0/1.360
Tue Dec  8 07:00:47.922 UTC
GigabitEthernet0/0/0/1.360 is up, line protocol is up
  Internet Address 10.36.13.2/30, Area 0
  Process ID LAB36, VRF LAB36-OSPF, Router ID 1.1.1.36, Network Type POINT_TO_POINT, Cost: 1
  Timer intervals configured, Hello 10, Dead 40, Wait 40, Retransmit 5
  Neighbor Count is 1, Adjacent neighbor count is 1
    Adjacent with neighbor 3.3.3.36

RP/0/0/CPU0:XR1#show ospf LAB36 vrf LAB36-OSPF neighbor
Tue Dec  8 07:00:48.522 UTC
Neighbor ID     Pri   State           Dead Time   Address         Interface
3.3.3.36        1     FULL/  -        00:00:39    10.36.13.1      GigabitEthernet0/0/0/1.360
    Neighbor is up for 00:00:44
```

## 3. XR2–R2 adjacency, remote route imported (~07:01 UTC)

```text
RP/0/0/CPU0:XR2#show ospf LAB36 vrf LAB36-OSPF neighbor
Tue Dec  8 07:01:32.459 UTC
Neighbor ID     Pri   State           Dead Time   Address         Interface
4.4.4.36        1     FULL/  -        00:00:34    10.36.24.2      GigabitEthernet0/0/0/1.360
    Neighbor is up for 00:01:18

RP/0/0/CPU0:XR2#show ospf LAB36 vrf LAB36-OSPF interface GigabitEthernet0/0/0/1.360
Tue Dec  8 07:01:34.869 UTC
GigabitEthernet0/0/0/1.360 is up, line protocol is up
  Internet Address 10.36.24.1/30, Area 0
  Process ID LAB36, VRF LAB36-OSPF, Router ID 2.2.2.36, Network Type POINT_TO_POINT, Cost: 1
  Timer intervals configured, Hello 10, Dead 40, Wait 40, Retransmit 5
  Neighbor Count is 1, Adjacent neighbor count is 1

R2#show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
2.2.2.36          0   FULL/  -        00:00:35    10.36.24.1      FastEthernet0/0.360

R2#show ip route ospf
O IA     10.36.1.1/32 [110/3] via 10.36.24.1, 00:01:24, FastEthernet0/0.360
O IA     10.36.13.0/30 [110/2] via 10.36.24.1, 00:01:24, FastEthernet0/0.360
```

## 4. Matching Domain-ID: Type-3 and DN-bit (~07:02 UTC)

```text
R2#show ip ospf database summary 10.36.1.1
Options: (No TOS-capability, DC, Downward)
LS Type: Summary Links(Network)
Link State ID: 10.36.1.1 (summary Network Number)
Advertising Router: 2.2.2.36
Network Mask: /32
      MTID: 0         Metric: 2

R2#show ip ospf database summary 10.36.13.0
Options: (No TOS-capability, DC, Downward)
LS Type: Summary Links(Network)
Link State ID: 10.36.13.0 (summary Network Number)
Advertising Router: 2.2.2.36
Network Mask: /30
      MTID: 0         Metric: 1

R2#show ip route 10.36.1.1
Routing entry for 10.36.1.1/32
  Known via "ospf 36", distance 110, metric 3, type inter area
  Last update from 10.36.24.1 on FastEthernet0/0.360

RP/0/0/CPU0:XR2#show ospf LAB36 vrf LAB36-OSPF database summary
Tue Dec  8 07:02:56.083 UTC
Options: (No TOS-capability, DC, DN)
LS Type: Summary Links (Network)
Link State ID: 10.36.1.1 (Summary Network Number)
Advertising Router: 2.2.2.36
Network Mask: /32
      TOS: 0  Metric: 2

RP/0/0/CPU0:XR2#show bgp vpnv4 unicast rd 65000:361 10.36.1.1/32 detail
Tue Dec  8 07:02:56.673 UTC
BGP routing table entry for 10.36.1.1/32, Route Distinguisher: 65000:361
Paths: (1 available, best #1)
    1.1.1.1 (metric 10) from 1.1.1.1 (1.1.1.1)
      Received Label 24019
      Origin incomplete, metric 2, localpref 100, valid, internal, best, group-best, import-candidate, not-in-vrf
      Extended community: OSPF domain-id:0x105:0x0000001af236 OSPF route-type:0:1:0x0 OSPF router-id:1.1.1.36 RT:65000:360

RP/0/0/CPU0:XR1#show bgp vpnv4 unicast rd 65000:361 10.36.1.1/32 detail
Tue Dec  8 07:03:09.662 UTC
BGP routing table entry for 10.36.1.1/32, Route Distinguisher: 65000:361
    Local Label: 24019 (with rewrite);
  Advertised to peers (in unique update groups):
    2.2.2.2
    10.36.13.1 from 0.0.0.0 (1.1.1.1)
      Origin incomplete, metric 2, localpref 100, weight 32768, valid, redistributed, best, group-best, import-candidate
      Extended community: OSPF domain-id:0x105:0x0000001af236 OSPF route-type:0:1:0x0 OSPF router-id:1.1.1.36 RT:65000:360
```

## 5. CE traffic and reverse OSPF route

```text
R1#ping 10.36.2.2 source 10.36.1.1 repeat 10
!!!!!!!!!!
Success rate is 100 percent (10/10), round-trip min/avg/max = 48/60/100 ms

R1#show ip route 10.36.2.2
Routing entry for 10.36.2.2/32
  Known via "ospf 36", distance 110, metric 3, type inter area
  Last update from 10.36.13.2 on FastEthernet0/0.360

R2#ping 10.36.1.1 source 10.36.2.2 repeat 10
!!!!!!!!!!
Success rate is 100 percent (10/10), round-trip min/avg/max = 52/62/84 ms
```

## 6. Mismatched Domain-ID on XR2: Type-5, DN, tag (~07:06 UTC)

```text
R2#show ip route 10.36.1.1
Routing entry for 10.36.1.1/32
  Known via "ospf 36", distance 110, metric 2
  Tag Complete, Path Length == 1, AS 65000, , type extern 2, forward metric 1
  Last update from 10.36.24.1 on FastEthernet0/0.360, 00:00:05 ago
      Route tag 3489725928

R2#show ip ospf database summary 10.36.1.1
Delete flag is set for this LSA
LS age: MAXAGE(3605)
Options: (No TOS-capability, DC, Downward)
LS Type: Summary Links(Network)
Link State ID: 10.36.1.1 (summary Network Number)
        MTID: 0         Metric: 16777215

R2#show ip ospf database external 10.36.1.1
Type-5 AS External Link States
Options: (No TOS-capability, DC, Downward)
LS Type: AS External Link
Link State ID: 10.36.1.1 (External Network Number )
Advertising Router: 2.2.2.36
Network Mask: /32
        Metric Type: 2 (Larger than any link state path)
        Metric: 2
        Forward Address: 0.0.0.0
        External Route Tag: 3489725928

RP/0/0/CPU0:XR2#show ospf LAB36 vrf LAB36-OSPF database external
Tue Dec  8 07:06:24.079 UTC
Type-5 AS External Link States
Options: (No TOS-capability, DC, DN)
LS Type: AS External Link
Link State ID: 10.36.1.1 (External Network Number)
Advertising Router: 2.2.2.36
Network Mask: /32
Metric Type: 2 (Larger than any link state path)
Metric: 2
External Route Tag: 3489725928
```

## 7. Restoration to matching Domain-ID and return to Type-3

```text
R2#show ip route 10.36.1.1
Routing entry for 10.36.1.1/32
  Known via "ospf 36", distance 110, metric 3, type inter area
  Last update from 10.36.24.1 on FastEthernet0/0.360, 00:01:12 ago

R2#show ip ospf database summary 10.36.1.1
Options: (No TOS-capability, DC, Downward)
LS Type: Summary Links(Network)
Link State ID: 10.36.1.1 (summary Network Number)
Advertising Router: 2.2.2.36
Network Mask: /32
        MTID: 0         Metric: 2

R2#show ip ospf database external 10.36.1.1
            OSPF Router with ID (4.4.4.36) (Process ID 36)

R2#ping 10.36.1.1 source 10.36.2.2 repeat 10
!!!!!!!!!!
Success rate is 100 percent (10/10), round-trip min/avg/max = 48/61/92 ms
```

The omitted output (in particular detailed header lines and unrelated LSAs) can be read from the original user-pasted conversation; this file is a clearly excerpted transcription, not a complete raw terminal dump.
