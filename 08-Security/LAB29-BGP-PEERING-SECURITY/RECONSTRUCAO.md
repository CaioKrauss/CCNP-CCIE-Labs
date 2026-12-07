# Reconstructed procedure — not show run

Historical CLI proves states and reset reasons; the current snapshot proves final configuration. The generation/cleanup commands below come from the conversation procedure and user report, not an R2 execution transcript.

## Initial XR2 limit

```text
router bgp 65000
 neighbor 10.0.24.2
  address-family ipv4 unicast
   maximum-prefix 2 75
```

## R2 — generate three test prefixes

```text
ip route 203.0.113.101 255.255.255.255 Null0
ip route 203.0.113.102 255.255.255.255 Null0
ip route 203.0.113.103 255.255.255.255 Null0
router bgp 65102
 network 203.0.113.101 mask 255.255.255.255
 network 203.0.113.102 mask 255.255.255.255
 network 203.0.113.103 mask 255.255.255.255
```

## R2 cleanup and XR2 recovery

```text
router bgp 65102
 no network 203.0.113.101 mask 255.255.255.255
 no network 203.0.113.102 mask 255.255.255.255
 no network 203.0.113.103 mask 255.255.255.255
exit
no ip route 203.0.113.101 255.255.255.255 Null0
no ip route 203.0.113.102 255.255.255.255 Null0
no ip route 203.0.113.103 255.255.255.255 Null0
! XR2
router bgp 65000
 neighbor 10.0.24.2
  address-family ipv4 unicast
   maximum-prefix 10 75
```

After committing and leaving configuration mode on XR2, `clear bgp 10.0.24.2` was advised. This command interrupts the session; it was not executed during documentation collection.

## GTSM and authentication

```text
! XR2
router bgp 65000
 neighbor 10.0.24.2
  ttl-security
  password clear <REDACTED>
! R2
router bgp 65102
 neighbor 10.0.24.1 ttl-security hops 1
 neighbor 10.0.24.1 password 0 <REDACTED>
```

Supply the same key locally on both sides; REDACTED is a placeholder. The encrypted authentication value stored in the XR running-config was also redacted. Do not use one device's encrypted value as a cleartext key on the other.
