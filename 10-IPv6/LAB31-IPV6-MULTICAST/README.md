# LAB 31 — IPv6 multicast PIM-SM / MLD / SPT

**2026-12-07. End-to-end multicast data plane validated.** Topology: R1 — XR1 (RP) — XR2 — R2. IPv6: R1/XR1 `2001:DB8:13::1/64`/`::2`; XR1/XR2 `2001:DB8:12::1/64`/`::2`; XR2/R2 `2001:DB8:24::1/64`/`::2`. RP XR1 `2001:DB8:13::2`. ASM group `FF1E::1234`, source R1 `2001:DB8:13::1`, receiver R2 Loopback31 `2001:DB8:31::2/128`.

**Troubleshooting:** initial R2 `ipv6 mld join-group FF1E::1234` on transit Fa0/0 yielded incoming Fa0/0 and outgoing Null; moving join to Loopback31 with `ipv6 pim` enabled led to outgoing Loopback31 Forward. R2 was already DR. Group `FF3E::1234` was abandoned for ASM.

**Original CLI evidence (user-pasted):**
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
The IOS result counts 16/17 evaluated requests, although 20 were requested. Full CLI transcripts remain in this project's conversation, not all reprinted here. **Contemporaneous complete show running-config backups were not available for this publication**; configuration reconstructed above is not a raw capture.

## Arquivo de evidências CLI

[Saídas do chat com cabeçalhos de comando e resultados selecionados](CLI-USER-EXCERPTS.txt). Trata-se de excertos de CLI original fornecida pelo usuário, com omissões e trechos assinalados, não de transcrição integral ou backup `show running-config`.
