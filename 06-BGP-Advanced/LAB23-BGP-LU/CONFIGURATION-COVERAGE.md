# LAB 23 — Configuration coverage

No complete final four-router running-config snapshot was recovered. No device was reconfigured or saved during this documentation task. Existing LAB 22 backups are not a final LAB 23 snapshot.

## R1 — observed BGP configuration

Source: user message aea4877e-a046-48ee-8499-fdd03d253894 in BGP LU analysis. This is a BGP section only; referenced route-map/prefix-list definitions are not a complete configuration.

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

```

## XR1/XR2 — instructions preserved from the historical assistant

The following are the exact proposed changes from the source conversation, NOT recovered running-configs or proof that each line was committed. Operational evidence confirms XR1 local origination/label 3, but does not recover every configuration line. R2 final configuration is unavailable.

### Proposed changes — message 677b8c29-4e2c-45f4-8f75-42d57566890f

```text
configure
!
interface Loopback23
 ipv4 address 203.0.113.24/32
!
route-policy LAB23-ALLOC
 if destination in (203.0.113.24/32) then
  pass
 else
  drop
 endif
end-policy
!
router bgp 65000
 address-family ipv4 unicast
  network 203.0.113.24/32
  allocate-label route-policy LAB23-ALLOC
!
commit
```

### Proposed changes — message 71f318b8-dafe-4230-a59e-050c5b6f422a

```text
configure
router bgp 65000
 neighbor 2.2.2.2
  address-family ipv4 labeled-unicast
   route-policy PASS-ALL in
   route-policy PASS-ALL out
commit
```

```text
configure
router bgp 65000
 neighbor 1.1.1.1
  address-family ipv4 labeled-unicast
   route-policy PASS-ALL in
   route-policy PASS-ALL out
commit
```

