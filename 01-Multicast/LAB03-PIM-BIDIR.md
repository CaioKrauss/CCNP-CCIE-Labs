# LAB 03 — Bidirectional PIM (BIDIR)

I used CE1 and CE3 as senders for `239.2.2.2`. With BIDIR, I wanted to see how both sources could use the same tree toward RR-P (`10.255.0.2`). The part that made it click for me was checking the DF election on both sides of PE2.

![My multicast topology](topology/multicast-eve-ng.png)

## What I configured

```cisco
ip pim bidir-enable
ip pim rp-address 10.255.0.2 BIDIR_GROUPS bidir
ip access-list standard BIDIR_GROUPS
 permit 239.2.2.2
! On CE2/CE3 receiver interfaces:
ip igmp join-group 239.2.2.2
```

I kept PIM and unicast reachability on the participating interfaces. I tested sources on CE1 and CE3.

## What I observed

- PE2 installed `(*,239.2.2.2)` with BIDIR flags and upstream direction toward RR-P.
- **Designated Forwarder (DF):** RR-P won on the PE2–RR-P link; PE2 won on the CE-facing link.
- The RP-tree packet counter rose **14 → 15 → 17**.
- The display showed **source count 0** while shared-tree counters increased.

## Why I kept the shared-tree counters

The output that stood out to me was `source count 0` while the counter went from 14 to 17. Once I looked at the shared tree and the DF on each link, those two numbers made sense together.

**BIDIR uses one shared `(*,G)` tree for multiple senders.** DF election controls who forwards toward the RP on each link. Unlike ASM's source-specific behavior, BIDIR does not rely on per-source SPT state or PIM Register.

```cisco
show ip pim interface df
show ip mroute 239.2.2.2
show ip mroute count
```

**Limit:** I did not preserve independent counter runs for each sender. This test did not measure RP failover.

**Evidence:** [CLI and counter captures](evidencias/LAB03_PIM_BIDIR.txt).
