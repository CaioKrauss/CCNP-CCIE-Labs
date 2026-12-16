# LAB 31 — IPv6 multicast PIM-SM / MLD / SPT

I first joined `FF1E::1234` on R2’s transit interface. Fa0/0 showed up as the incoming interface and the outgoing list was Null. R2 was already the DR. I moved the MLD join to Loopback31, enabled `ipv6 pim` there and finally saw `Loopback31, Forward`. I used `FF1E::1234` for ASM after setting aside `FF3E::1234`.

## My setup on 7 December 2026

Topology: R1 — XR1 (RP) — XR2 — R2. IPv6: R1/XR1 `2001:DB8:13::1/64`/`::2`; XR1/XR2 `2001:DB8:12::1/64`/`::2`; XR2/R2 `2001:DB8:24::1/64`/`::2`. RP XR1 `2001:DB8:13::2`. ASM group `FF1E::1234`, source R1 `2001:DB8:13::1`, receiver R2 Loopback31 `2001:DB8:31::2/128`.

## What I saw on the routers

```text
XR2 show pim ipv6 topology:
(*,ff1e::1234) JP: Join(00:00:51)
RP: 2001:db8:13::2
RPF: GigabitEthernet0/0/0/0,fe80::5200:ff:fe09:1
  GigabitEthernet0/0/0/1 fwd Join(00:03:00)

XR1 show pim ipv6 topology:
(*,ff1e::1234)
RP: 2001:db8:13::2*
  GigabitEthernet0/0/0/0 fwd Join
(2001:db8:13::1,ff1e::1234) SPT
RPF: GigabitEthernet0/0/0/1
  GigabitEthernet0/0/0/0 fwd Join

R2 show ipv6 mroute FF1E::1234:
(2001:DB8:13::1, FF1E::1234), flags: SJT
 Incoming interface: FastEthernet0/0
 Inherited Outgoing interface list:
   Loopback31, Forward

R1 ping ipv6 FF1E::1234 source 2001:DB8:13::1 repeat 20:
16 multicast replies and 0 errors
Success rate is 94 percent (16/17), RTT 24/36/76 ms
Replies from 2001:DB8:31::2
```

I asked for 20 probes. IOS evaluated 17 and reported **16/17 (94%)**. I kept that denominator because it’s what the router counted. The replies came from R2’s Loopback31, which confirmed delivery to the receiver.

[Original CLI excerpts](CLI-USER-EXCERPTS.txt) include the commands and selected responses, with omissions marked. I reconstructed the setup from my notes and CLI. I don’t have full running configs from that session.
