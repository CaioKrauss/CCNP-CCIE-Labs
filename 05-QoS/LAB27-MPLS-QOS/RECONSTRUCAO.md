# Reconstructed procedure — not a collected show run

Commands reorganized from conversation suggestions and objects confirmed in outputs/current configuration. Do not execute automatically. The XR policy failed during attachment; IOS did not prove remarking of local pings.

## XR1 — failed historical attempt

```text
configure
class-map match-any LAB27-VOICE
 match dscp ef
 end-class-map
class-map match-any LAB27-BE
 match dscp default
 end-class-map
policy-map LAB27-QOS
 class LAB27-VOICE
  set mpls experimental imposition 5
 class LAB27-BE
  set mpls experimental imposition 0
 class class-default
  set mpls experimental imposition 0
 end-policy-map
commit
interface GigabitEthernet0/0/0/1
 service-policy input LAB27-QOS
commit
show configuration failed
```

The final attachment was rejected by NetIO. This procedure does not indicate forwarding success. Another attempt, `policy-map LAB27-DSCP-TEST / class class-default / set dscp ef`, also failed when attached to the same interface.

## R1 — organized excerpt from current configuration

```text
ip access-list extended LAB27-VOICE-TRAFFIC
 permit icmp host 3.3.3.3 host 4.4.4.4
class-map match-any LAB27-VOICE
 match ip dscp ef
 match access-group name LAB27-VOICE-TRAFFIC
policy-map LAB27-MARK-DSCP
 class LAB27-VOICE
  set ip dscp ef
 class class-default
  set ip dscp default
interface FastEthernet0/0
 service-policy output LAB27-MARK-DSCP
```

On R2, reverse the ACL source/destination. Its LAB27-VOICE class contains only the ACL match in the current snapshot. LAB27-MPLS, defined on R1, is not attached to the interface.

## Extended ping — reconstructed procedure

Choose protocol ip, destination 4.4.4.4, extended commands y, source 3.3.3.3, ToS184 and sweep n. The real excerpt confirms the ToS184 field; the rest of this dialog is a procedure, not a transcript. Reverse source and destination for the return direction. Observed evidence is in the original screenshots.
