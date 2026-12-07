# Network Security — Lab Results

**Status:** A dedicated lab is documented below; the additional scenarios remain planned.

## What I want to test

I want to test CoPP, uRPF, ACLs, DHCP snooping, DAI and AAA without hiding valid traffic failures.

## What I will record

Explicit allowed/denied test packets, matching rule counters and impact on legitimate traffic.

**What I will not assume:** A security rule in the running-config is not evidence that it matched a packet.

When I run this lab, I will link the real configs, CLI outputs and results here. I will use my [short lab template](../LAB-TEMPLATE.md).

## Documented lab

- [LAB 29 — BGP Peering Security](LAB29-BGP-PEERING-SECURITY/): maximum-prefix CEASE/recovery, GTSM and TCP MD5 with transient BADAUTH and final Established. No negative TTL test or attack simulation was performed.

