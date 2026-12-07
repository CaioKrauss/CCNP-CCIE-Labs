# Reconstructed minimal configuration — not show run

This procedure combines steps from the conversation and current configuration. XR1's complete historical BGP section is in configs/XR1-bgp-historical.txt; all four complete current running-configs are in the shared snapshot. Do not treat this selection as a complete backup.

```text
! R1
ip route 198.51.100.0 255.255.255.0 Null0
router bgp 65101
 network 198.51.100.0 mask 255.255.255.0
 neighbor 10.0.13.2 remote-as 65000
! R2 — advertisement intentionally unauthorized by the local record
ip route 198.51.100.0 255.255.255.0 Null0
router bgp 65102
 network 198.51.100.0 mask 255.255.255.0
 neighbor 10.0.24.1 remote-as 65000
! XR1 e XR2, em cada equipamento
router bgp 65000
 rpki route 198.51.100.0/24 max 24 origin 65101
```

On XR2, the initial pass-through policy allowed observation of the advertisement before filtering:

```text
route-policy PASS-ALL
 pass
end-policy
router bgp 65000
 neighbor 10.0.24.2
  remote-as 65102
  address-family ipv4 unicast
   route-policy PASS-ALL in
   route-policy PASS-ALL out
```

Final filter state observed in current configuration:

```text
route-policy LAB28-RPKI-IN
 if validation-state is invalid then
  drop
 else
  pass
 endif
end-policy
router bgp 65000
 neighbor 10.0.24.2
  address-family ipv4 unicast
   route-policy LAB28-RPKI-IN in
```

XR changes require commit. The iBGP session between 1.1.1.1 and 2.2.2.2, IGP and interfaces are inherited prerequisites documented in the backups, not created by this excerpt. Do not remove other labs' policies when reproducing it.
