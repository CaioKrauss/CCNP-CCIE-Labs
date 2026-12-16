# My IPv6 Studies

I first tested IPv6 multicast with seven routers. Later I came back to it on my four-router backbone, then used that same setup to compare how 6VPE and 6PE carry IPv6.

I kept the first set of tests in [LAB 05 — IPv6 Multicast](../01-Multicast/LAB05-IPv6-Multicast.md).

## What I tested

- **OSPFv3:** IPv6 loopback reachability in the seven-router topology.
- **ASM:** PIM-SM and static RP `2001:DB8:100::1`.
- **SSM:** MLDv2 source-specific joins and permitted/unselected-source tests.
- **Forwarding:** both receiver sites replied to the selected source's multicast probes.

The [post-test running configs](../01-Multicast/configs/snapshot-2026-11-13/) are published. They do **not** prove startup persistence.

## What I still need to test

MLDv1, Neighbor Discovery, ICMPv6 troubleshooting, PMTUD, MP-BGP and IPv6 security are **not covered** by the completed multicast test.

## LABs 32–34 (2026-12-07)

- [LAB 32 — IPv6 PIM-SM/MLD](LAB31-IPV6-MULTICAST/README.md): multicast SPT and receiver replies verified.
- [LAB 33 — 6VPE](LAB32-6VPE/README.md): VPNv6/MPLS labels and 5/5 CE pings in both directions.
- [LAB 34 — 6PE](LAB33-6PE/README.md): IPv6 labeled-unicast and 5/5 CE pings in both directions.

The original CLI excerpts are included in the reports; complete contemporaneous router running-config backups were not recovered.
