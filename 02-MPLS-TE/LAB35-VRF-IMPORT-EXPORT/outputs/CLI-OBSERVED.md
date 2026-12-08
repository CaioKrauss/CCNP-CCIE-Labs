# LAB 35 — Direct user-provided CLI evidence

Session device timestamps: **Tue Dec 8 2026 UTC**, primarily 06:41–06:51. Blocks here reproduce selected original commands and output lines from user messages in this project, in chronological order. **Ellipses are intentionally omitted output**, and the labels between code fences are editorial. This is not an on-demand live collection or a complete concatenation of every command.

## 1. Initial XR2 commit rejection (06:41:35 UTC)

```text
RP/0/0/CPU0:XR2(config)#show configuration failed
Tue Dec  8 06:41:35.801 UTC
!! SEMANTIC ERRORS: This configuration was rejected by
!! the system due to semantic errors.

vrf LAB32-6VPE
 address-family ipv6 unicast
  export route-policy LAB35-EXPORT-RT
!!% Could not find entry in list: Policy [LAB35-EXPORT-RT] must be defined before it can be attached.
 !
!
end
RP/0/0/CPU0:XR2(config)#end
Uncommitted changes found, commit them before exiting(yes/no/cancel)? [cancel]:no
```

## 2. XR2 successful policy association and VPNv6 state (06:46 UTC)

```text
RP/0/0/CPU0:XR2(config-vrf-af)#commit
Tue Dec  8 06:46:29.891 UTC
RP/0/0/CPU0:XR2#show running-config route-policy LAB35-EXPORT-RT
Tue Dec  8 06:46:37.400 UTC
route-policy LAB35-EXPORT-RT
  pass
end-policy
!
RP/0/0/CPU0:XR2#show running-config vrf LAB32-6VPE
Tue Dec  8 06:46:37.450 UTC
vrf LAB32-6VPE
 address-family ipv6 unicast
  import route-target
   65000:320
  !
  export route-policy LAB35-EXPORT-RT
  export route-target
   65000:320
  !
 !
!
RP/0/0/CPU0:XR2#show bgp vpnv6 unicast summary
Tue Dec  8 06:46:37.900 UTC
Neighbor        Spk    AS MsgRcvd MsgSent   TblVer  InQ OutQ  Up/Down  St/PfxRcd
1.1.1.1           0 65000      64      51       26    0    0 00:20:01          2
```

## 3. Before selective export (06:47 UTC)

```text
RP/0/0/CPU0:XR2#show bgp vpnv6 unicast
Tue Dec  8 06:47:20.817 UTC
Route Distinguisher: 65000:321
*>i2001:db8:320:1::/64
                      1.1.1.1                  0    100      0 ?
*>i2001:db8:1320::/64 1.1.1.1                  0    100      0 ?
Route Distinguisher: 65000:322 (default for vrf LAB32-6VPE)
*>i2001:db8:320:1::/64
                      1.1.1.1                  0    100      0 ?
*> 2001:db8:320:2::/64
                      2001:db8:2432::2
                                               0         32768 ?
*>i2001:db8:1320::/64 1.1.1.1                  0    100      0 ?
*> 2001:db8:2432::/64 ::                       0         32768 ?
Processed 6 prefixes, 6 paths
```

R2 ping before final selective attachment:

```text
R2#ping ipv6 2001:DB8:320:1::1 source 2001:DB8:320:2::2
Sending 5, 100-byte ICMP Echos to 2001:DB8:320:1::1, timeout is 2 seconds:
Packet sent with a source address of 2001:DB8:320:2::2
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 44/48/52 ms
```

## 4. Selective prefix-set and route-policy confirmed in XR2 running-config (06:48 UTC)

```text
RP/0/0/CPU0:XR2#show running-config route-policy LAB35-EXPORT-SELECTIVE
Tue Dec  8 06:48:37.162 UTC
route-policy LAB35-EXPORT-SELECTIVE
  if destination in LAB35-PFX-EXPORT then
    set extcommunity rt (65000:350) additive
  endif
  pass
end-policy
!
RP/0/0/CPU0:XR2#show running-config prefix-set LAB35-PFX-EXPORT
Tue Dec  8 06:48:38.242 UTC
prefix-set LAB35-PFX-EXPORT
  2001:db8:320:2::/64
end-set
!
```

## 5. Exported RTs differ by destination, confirmed locally on XR2 and remotely on XR1

```text
RP/0/0/CPU0:XR2#show bgp vpnv6 unicast rd 65000:322 2001:DB8:320:2::/64 detail
Tue Dec  8 06:49:56.737 UTC
BGP routing table entry for 2001:db8:320:2::/64, Route Distinguisher: 65000:322
    Local Label: 24010 (with rewrite);
Paths: (1 available, best #1)
  Advertised to peers (in unique update groups):
    1.1.1.1
      Extended community: RT:65000:320 RT:65000:350

RP/0/0/CPU0:XR2#show bgp vpnv6 unicast rd 65000:322 2001:DB8:2432::/64 detail
Tue Dec  8 06:49:57.287 UTC
BGP routing table entry for 2001:db8:2432::/64, Route Distinguisher: 65000:322
    Local Label: 24010 (with rewrite);
Paths: (1 available, best #1)
  Advertised to peers (in unique update groups):
    1.1.1.1
      Extended community: RT:65000:320

RP/0/0/CPU0:XR1#show bgp vpnv6 unicast rd 65000:322 2001:DB8:320:2::/64 detail
Tue Dec  8 06:50:09.296 UTC
BGP routing table entry for 2001:db8:320:2::/64, Route Distinguisher: 65000:322
Paths: (1 available, best #1)
    2.2.2.2 (metric 10) from 2.2.2.2 (2.2.2.2)
      Received Label 24010
      Origin incomplete, metric 0, localpref 100, valid, internal, best, group-best, import-candidate, not-in-vrf
      Extended community: RT:65000:320 RT:65000:350

RP/0/0/CPU0:XR1#show bgp vpnv6 unicast rd 65000:322 2001:DB8:2432::/64 detail
Tue Dec  8 06:50:09.546 UTC
BGP routing table entry for 2001:db8:2432::/64, Route Distinguisher: 65000:322
Paths: (1 available, best #1)
    2.2.2.2 (metric 10) from 2.2.2.2 (2.2.2.2)
      Received Label 24010
      Origin incomplete, metric 0, localpref 100, valid, internal, best, group-best, import-candidate, not-in-vrf
      Extended community: RT:65000:320
```

## 6. XR1 isolated import VRF confirmed by its VPNv6, RIB and VRF BGP outputs (06:51 UTC)

```text
RP/0/0/CPU0:XR1#show bgp vpnv6 unicast
Tue Dec  8 06:51:45.709 UTC
Route Distinguisher: 65000:350 (default for vrf LAB35-IMPORT-TEST)
*>i2001:db8:320:2::/64
                      2.2.2.2                  0    100      0 ?
Processed 7 prefixes, 7 paths

RP/0/0/CPU0:XR1#show route vrf LAB35-IMPORT-TEST ipv6
Tue Dec  8 06:51:45.779 UTC
Gateway of last resort is not set
B    2001:db8:320:2::/64
      [200/0] via ::ffff:2.2.2.2 (nexthop in vrf default), 00:00:01

RP/0/0/CPU0:XR1#show bgp vrf LAB35-IMPORT-TEST ipv6 unicast
Tue Dec  8 06:51:46.189 UTC
BGP VRF LAB35-IMPORT-TEST, state: Active
BGP Route Distinguisher: 65000:350
Route Distinguisher: 65000:350 (default for vrf LAB35-IMPORT-TEST)
*>i2001:db8:320:2::/64
                      2.2.2.2                  0    100      0 ?
Processed 1 prefixes, 1 paths
```

**Evidence boundary:** No CE ping was pasted after the final import VRF creation. `show running-config vrf LAB35-IMPORT-TEST`, final XR2 `show running-config vrf LAB32-6VPE`, complete R1/XR1/XR2/R2 show runs and startup persistence were **not** provided at final lab state. Existing earlier snapshots must not be relabeled.
