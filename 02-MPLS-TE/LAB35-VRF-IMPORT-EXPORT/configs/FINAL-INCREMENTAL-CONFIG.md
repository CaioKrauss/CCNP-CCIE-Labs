# LAB 36 — Incremental configuration and provenance

**This is not a full running-config or a restore backup.** Exact lines are reproduced when observed in user CLI; where no `show running-config` was supplied, the intended commands are separated and marked *inferred from subsequent operational output*. Keep baseline 6VPE service, MP-BGP VPNv6, SR-MPLS and all previous lab policies.

## XR2 — observed committed objects

The following **policy and prefix-set are directly confirmed** by user `show running-config` after creation:

```cisco
prefix-set LAB35-PFX-EXPORT
  2001:db8:320:2::/64
end-set
!
route-policy LAB35-EXPORT-SELECTIVE
  if destination in LAB35-PFX-EXPORT then
    set extcommunity rt (65000:350) additive
  endif
  pass
end-policy
!
```

Earlier **directly observed XR2 show run** before swapping to the selective policy:

```cisco
route-policy LAB35-EXPORT-RT
  pass
end-policy
!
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
```

The later command to replace the policy was supplied by the assistant, not followed by a new `show running-config vrf` in this conversation. **The working new attachment is inferred from the observed differential RT results** (selected /64 obtains RT350; other /64 does not):

```cisco
vrf LAB32-6VPE
 address-family ipv6 unicast
  import route-target
   65000:320
  !
  export route-policy LAB35-EXPORT-SELECTIVE
  export route-target
   65000:320
  !
 !
!
```

## XR1 — test import VRF

The following commands were recommended and the resulting import verified by original `show bgp`, `show route` and VRF RD. The **final running-config was not pasted**, so this is an inferred incremental reconstruction, **not an exact backup**:

```cisco
vrf LAB35-IMPORT-TEST
 address-family ipv6 unicast
  import route-target
   65000:350
  !
 !
!
router bgp 65000
 vrf LAB35-IMPORT-TEST
  rd 65000:350
  address-family ipv6 unicast
   label mode per-vrf
  !
 !
!
```

The original `LAB32-6VPE` on XR1 continues to receive both XR2 prefixes in BGP, with RD 65000:321, and the isolated LAB35-IMPORT-TEST table receives just the selected route. **No R1/R2 device configuration changes are required** by LAB 36.

## Why keep these distinctions?

The existing [LAB 35 full show runs from ~03:48 local](../../../06-BGP-Advanced/LAB34-BGP-RTC/configs/current-2026-12-08/) show earlier LAB 36 preparation but **not** the final `LAB35-EXPORT-SELECTIVE` and `LAB35-IMPORT-TEST` state. They are useful historical snapshots, not final LAB 36 device restores. Do not duplicate or relabel them.
