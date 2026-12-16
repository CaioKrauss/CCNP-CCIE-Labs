# LAB 27 — MPLS QoS: DSCP EF and MPLS TC

I could see the markings in Wireshark, but I couldn’t show that my policy put them there. XR1 accepted the policy definition and returned `NetIO Invalid argument` when I tried to attach it. On the Cisco 7200 I got the output policy attached, but my locally generated pings left the voice class at zero packets.

That left two questions open. Did the policy remark the packets, and did DSCP EF cause the MPLS TC value I saw?

## Purpose and tested scope

DSCP identifies the class in the IP header; EF uses value 46. MPLS TC is a three-bit field displayed as EXP in this Wireshark version. Seeing EF and TC5 in the same packet proves those markings coexist at that point, but does not identify which device or policy produced them. The EXP/TC terminology distinction is described in [RFC 5462](https://www.rfc-editor.org/rfc/rfc5462.html).

## Topology and addressing

```text
R1 IOS7200 AS65101 -- XR1 IOS XRv 6.3.1 AS65000 -- XR2 IOS XRv 6.3.1 AS65000 -- R2 IOS7200 AS65102
Lo0 3.3.3.3/32        Lo0 1.1.1.1/32              Lo0 2.2.2.2/32              Lo0 4.4.4.4/32
```

| Link | Left side | Right side |
|---|---|---|
| R1–XR1 | R1 Fa0/0 10.0.13.1/30 | XR1 Gi0/0/0/1 10.0.13.2/30 |
| XR1–XR2 primary | XR1 Gi0/0/0/0 10.0.12.1/30 | XR2 Gi0/0/0/0 10.0.12.2/30 |
| XR1–XR2 inherited additional link | XR1 Gi0/0/0/2 10.0.12.5/30 | XR2 Gi0/0/0/2 10.0.12.6/30 |
| XR2–R2 | XR2 Gi0/0/0/1 10.0.24.1/30 | R2 Fa0/0 10.0.24.2/30 |

The additional link and interface addresses were confirmed in the current collection. This scenario inherits IS-IS, MPLS/LDP/SR and earlier services; it is not a clean installation. Peer AS numbers and router IDs also appear in historical CLI. Loopback addresses are those used in this isolated environment.

## 1. XR1: policy creation versus attachment

The show running-config output from December 3 at 02:10:26 UTC recorded:

```text
policy-map LAB27-QOS
 class LAB27-VOICE
  set mpls experimental imposition 5
 !
 class LAB27-BE
  set mpls experimental imposition 0
 !
 class class-default
  set mpls experimental imposition 0
 !
 end-policy-map
```

[Complete historical excerpt](configs/XR1-policy-historical.txt). An earlier version marked class-default with 5 and was later replaced by the version above. A policy's existence does not mean it is attached to an interface.

When `service-policy input LAB27-QOS` was applied to Gi0/0/0/1, the commit failed and reverted the operation. Diagnostics recorded:

```text
interface GigabitEthernet0/0/0/1
 service-policy input LAB27-QOS
!!% 'NetIO' detected the 'warning' condition 'Netio or a feature DLL returned:': Invalid argument
```

The `LAB27-DSCP-TEST` attempt, with `set dscp ef` in class-default, failed on the same interface with the same error. These are observed failures on this XRv 6.3.1 instance; they do not establish that every IOS XR platform rejects QoS. The current snapshot contains LAB27-QOS defined but not attached; LAB27-DSCP-TEST is absent from the current running-config. The attempted `show qos interface GigabitEthernet0/0/0/0 output` command was also rejected by the CLI.

## 2. IOS7200: attached policy and counters

R1 and R2 received ICMP ACLs between loopbacks, class LAB27-VOICE and output policy LAB27-MARK-DSCP on FastEthernet0/0. Current configuration confirms these objects. R1 also has LAB27-MPLS defined without an associated service-policy attachment; its presence does not prove MPLS marking.

| Historical evidence | R1 → R2 | R2 → R1 |
|---|---|---|
| Ping sourced from loopback | 100/100, RTT 32/54/92 ms | 100/100, RTT 1/14/60 ms |
| LAB27-VOICE | 0 packets, 0 bytes | 0 packets, 0 bytes |
| Packets marked EF | 0 | 0 |
| class-default | 218 packets / 30952 bytes | 208 packets / 27058 bytes |

The ACLs were `permit icmp host 3.3.3.3 host 4.4.4.4` on R1 and the inverse on R2. Despite connectivity, counters do not support the claim that these locally originated pings traversed the intended classification. Do not extrapolate this behavior to transit traffic without testing it. Another ping accidentally enabled sweep and ended with 1096/1096 replies; this is not a controlled remarking test.

## 3. Real Wireshark screenshots

### Before: DSCP 0

![Original: DSCP default 0; 3.3.3.3 to 4.4.4.4](images/01-dscp0.png)

DS field 0x00, DSCP CS0/default 0, ICMP from R1 to R2. It does not show EF.

### Generating traffic with ToS 184

![Original: ping prompt with Type of service 184](images/02-ping-tos184.png)

184 decimal = 0xb8, corresponding to DSCP46 with ECN0. This excerpt shows the ToS selection, but not the complete ping dialog or a hostname prompt. It therefore cannot independently identify which router originated the command.

### EF46 in IP

![Original: DSCP EF46, 3.3.3.3 to 4.4.4.4](images/03-dscp-ef46.png)

The IP packet has DS field 0xb8 and Expedited Forwarding (46). This is direct evidence of EF, not policy remarking.

### TC5 in MPLS

![Original: frame 2816 with label 16003 and EXP5](images/04-mpls-tc5.png)

Frame 2816, label 16003, EXP/TC5, S=1 and MPLS TTL254; IP 4.4.4.4 → 3.3.3.3, therefore R2 → R1. The label is an observed value, not a fixed design value.

### EF and TC5 in the same packet

![Original: same packet with MPLS TC5 and IP EF46](images/05-same-packet-ef46-tc5.png)

The excerpt expands MPLS (label16003, TC5) and IP (4.4.4.4 → 3.3.3.3, DSCP EF46) simultaneously. **Do not confuse it with the earlier IP EF screenshot in the R1 → R2 direction.** Files are intact copies of the attached PNGs, with original names and SHA-256 recorded in the [manifest](images/manifest.json).

## Limitations and review

- Proven: XR1 policy created; attachment commits rejected; IOS policy attached; zero class counters; successful pings; DSCP0, EF46, TC5 and simultaneous EF/TC5.
- Not proven: effective policy remarking, causal DSCP→TC mapping, queuing/priority under congestion, end-to-end QoS or uniform/pipe/short-pipe models.
- No PCAP/PCAPNG was recovered; original screenshots are available without visual reconstruction. The exact capture point is not identified in every excerpt.
- Closing the gap would require controlled transit traffic and before/after comparisons using counters and captures at label-imposition points. This test was not performed for this publication.

## Useful commands

```text
show running-config policy-map LAB27-QOS
show configuration failed
show policy-map interface FastEthernet0/0
show access-lists LAB27-VOICE-TRAFFIC
ping 4.4.4.4 source 3.3.3.3 repeat 100
```

Use show configuration failed within the XR configuration session after a rejected commit. In Wireshark, `ip.dsfield.dscp == 46` identifies EF and `mpls.exp == 5` identifies the field displayed as EXP. Reading both headers together is this lab's main evidence.

## Sources and files

Primary source: [BGP LU analysis conversation](https://chatgpt.com/c/6b0cfba6-73f0-83e8-8e61-fbdb3779000b). Message IDs in outputs provide traceability; conversation access depends on the account. Documented on 2026-12-06.

- [Complete historical CLI for this lab](outputs/historical-cli.txt): sanitized CLI excerpts from my session.
- [Structured message index](outputs/source-index.json).
- [Configurations and temporal coverage](configs/README.md).
- [Four complete current running-configs and diagnostics](../../09-Automation/snapshots/LAB27-29-2026-12-06/).
- [Reconstructed procedure, not show run](RECONSTRUCAO.md).

The most useful screenshot for me is the one where I can expand both headers on the same packet. To show that my policy caused the marking, I’d repeat the test with transit traffic and compare the counters and packet headers on both sides of the policy.
