# LAB 37 — Incremental commands and provenance

**Not a full final running-config.** These blocks reproduce incremental configuration **proposed in the chat** and confirmed indirectly by operational output, plus two corrected errors. The exact final `show running-config` on all four nodes was not pasted; do not mislabel this as a backup.

## Addressing and OSPF CE interfaces

**R1 IOS 7200**
```cisco
interface FastEthernet0/0.360
 encapsulation dot1Q 360
 ip address 10.36.13.1 255.255.255.252
 ip ospf network point-to-point
!
interface Loopback36
 ip address 10.36.1.1 255.255.255.255
!
router ospf 36
 router-id 3.3.3.36
 network 10.36.13.0 0.0.0.3 area 0
 network 10.36.1.1 0.0.0.0 area 0
 passive-interface Loopback36
```

**R2 IOS 7200**
```cisco
interface FastEthernet0/0.360
 encapsulation dot1Q 360
 ip address 10.36.24.2 255.255.255.252
 ip ospf network point-to-point
!
interface Loopback36
 ip address 10.36.2.2 255.255.255.255
!
router ospf 36
 router-id 4.4.4.36
 network 10.36.24.0 0.0.0.3 area 0
 network 10.36.2.2 0.0.0.0 area 0
 passive-interface Loopback36
```

## XR1 and XR2 IOS XR — VRF, BGP VPNv4, OSPF

**XR1**
```cisco
vrf LAB36-OSPF
 address-family ipv4 unicast
  import route-target
   65000:360
  !
  export route-target
   65000:360
!
interface GigabitEthernet0/0/0/1.360
 encapsulation dot1q 360
 vrf LAB36-OSPF
 ipv4 address 10.36.13.2 255.255.255.252
 no shutdown
!
router bgp 65000
 vrf LAB36-OSPF
  rd 65000:361
  address-family ipv4 unicast
   label mode per-vrf
   redistribute ospf LAB36
!
router ospf LAB36
 vrf LAB36-OSPF
  router-id 1.1.1.36
  domain-id type 0105 value 0000001AF236
  redistribute bgp 65000
  area 0
   interface GigabitEthernet0/0/0/1.360
    network point-to-point
```

**XR2**
```cisco
vrf LAB36-OSPF
 address-family ipv4 unicast
  import route-target
   65000:360
  !
  export route-target
   65000:360
!
interface GigabitEthernet0/0/0/1.360
 encapsulation dot1q 360
 vrf LAB36-OSPF
 ipv4 address 10.36.24.1 255.255.255.252
 no shutdown
!
router bgp 65000
 vrf LAB36-OSPF
  rd 65000:362
  address-family ipv4 unicast
   label mode per-vrf
   redistribute ospf LAB36
!
router ospf LAB36
 vrf LAB36-OSPF
  router-id 2.2.2.36
  domain-id type 0105 value 0000001AF236
  redistribute bgp 65000
  area 0
   interface GigabitEthernet0/0/0/1.360
    network point-to-point
```

## Corrections and temporary experiment

1. **Invalid XR1 initial proposed value** `domain-id type 0105 value 1AF236` resulted in a semantic rejection. Used corrected six-byte hexadecimal value `0000001AF236` on both PEs.
2. **OSPF network type mismatch** (R1 broadcast default versus XR1 point-to-point) caused XR1 `Unexpected non-zero DR 10.36.13.1`. Set `ip ospf network point-to-point` on **both** CE Fa0/0.360 subinterfaces. Both sites later reached FULL.
3. **Temporary test XR2 only** (proposed commands, outcome verified by R2 O E2 and Type-5):
```cisco
router ospf LAB36
 vrf LAB36-OSPF
  no domain-id type 0105 value 0000001AF236
  domain-id type 0105 value 0000001AF237
```
4. **Restore XR2 only** (proposed commands, outcome verified by return of O IA and successful ping):
```cisco
router ospf LAB36
 vrf LAB36-OSPF
  no domain-id type 0105 value 0000001AF237
  domain-id type 0105 value 0000001AF236
```

**Provenance:** all of the above are incremental commands supplied in conversation and operationally corroborated. They have **not** been retrieved as full running-config snapshots after LAB 37. Existing earlier LAB 35 full snapshots are historical and do not capture this lab state.
