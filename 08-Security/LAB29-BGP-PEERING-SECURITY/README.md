# LAB 29 — BGP Peering Security

**Result: Maximum-Prefix triggered CEASE; peering recovered with limit10/75; TTL Security and MD5 configured on both peers; final session Established.** The LAB28 RPKI policy remained attached. Cleartext passwords and stored MD5 authentication values were removed from all published files.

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

## Complementary protections

Maximum-Prefix limits advertisement volume on the peering. GTSM uses received TTL to check proximity consistent with the expected neighbor ([RFC 5082](https://www.rfc-editor.org/rfc/rfc5082.html)). TCP MD5 authenticates TCP segments using a shared key; it does not encrypt BGP contents ([RFC 2385](https://www.rfc-editor.org/rfc/rfc2385.html), a historical mechanism later superseded in the RFC series by TCP-AO). This lab validates the MD5 mechanism available on the devices used.

## 1. Maximum-Prefix: limit and actual failure

On XR2, eBGP neighbor10.0.24.2 AS65102, IPv4 unicast AF:

```text
maximum-prefix 2 75
```

The December 4, 04:20:32 UTC output still showed Established, 1 accepted prefix, maximum2 and a 75% warning threshold. After test advertisements, at 04:20:58:

```text
BGP state = Idle
Maximum prefixes allowed 2
Threshold for warning message 75%, restart interval 0 min
Last reset 00:00:06, due to Peer exceeding maximum prefix limit (CEASE notification sent - maximum number of prefixes reached)
Peer had exceeded the max. no. of prefixes configured.
Error Code: maximum number of prefixes reached
```

2 is the configured ceiling; 75 is a warning percentage, not 75 prefixes. CEASE and its reason prove limit enforcement without relying only on interpreting Idle. Complete CLI is in the historical outputs.

## 2. Recovery

R2 announcements for `203.0.113.101/32`, `.102/32` and `.103/32` and their corresponding Null0 static routes were removed; XR2 changed to `maximum-prefix 10 75`. Cleanup was reported by the user in this request and instructed in the history; **literal R2 command execution was not pasted**. The current snapshot confirms those three announcements/static routes are absent. Later XR2 output confirms maximum10 and Established.

The generation/cleanup procedure is in [RECONSTRUCAO.md](RECONSTRUCAO.md), explicitly labeled as a reconstruction. History records later administrative resets; do not confuse the latest reset after `clear bgp` with the first CEASE caused by excessive prefixes.

## 3. GTSM

Excerpts from collected current configuration:

```text
! XR2
router bgp 65000
 neighbor 10.0.24.2
  ttl-security
! R2
router bgp 65102
 neighbor 10.0.24.1 ttl-security hops 1
```

Historical `show bgp neighbors 10.0.24.2` output shows `TTL security is configured` and Established. This proves enablement and operational coexistence. No negative low-TTL test or BGP-segment TTL capture was performed; do not present attack protection as an executed attack test.

## 4. TCP MD5 and transient BADAUTH

The user pasted filtered running-config outputs from both peers. Published lines preserve commands while removing authentication material:

```text
! R2 — historical
 neighbor 10.0.24.1 password <REDACTED>
! XR2 — historical
  password encrypted <REDACTED>
```

At 04:23:56 UTC:

```text
%IP-TCP-3-BADAUTH : Invalid MD5 digest from 10.0.24.2:26796 to 10.0.24.1:179
```

The error proves rejection of a signature at that instant. It is consistent with a configuration transition between peers, but the log alone does not identify the exact cause. After both sides were configured, at 04:25:30:

```text
BGP state = Established, up for 00:00:59
Policy for incoming advertisements is LAB28-RPKI-IN
Maximum prefixes allowed 10
Threshold for warning message 75%, restart interval 0 min
TTL security is configured
```

Password configuration outputs from both sides and the subsequent Established state support recovery with MD5. Current collection also confirms both sides are configured. No password or encrypted authentication value was included in public documentation.

## Result and limitations

| Check | Conclusion |
|---|---|
| Excessive prefixes | Maximum-prefix CEASE proven |
| Recovery | Established with ceiling10/75 |
| GTSM | Configured on both sides; session operational |
| MD5 | Configured on both sides, historical BADAUTH and recovery |
| RPKI | LAB28-RPKI-IN preserved; 0 prefixes accepted from peer in final output |
| Startup/reboot | Persistence not checked in this collection |

No attack test, negative TTL test, convergence measurement or TCP MD5 PCAP capture was performed. Screenshots sent in the conversation belong to LAB27; no images were fabricated for LAB28/29.

## Review commands

```text
show bgp neighbors 10.0.24.2
show running-config router bgp 65000
show ip bgp neighbors 10.0.24.1
show ip bgp summary
```

Use XR2 for the first two commands and R2 for the others. Interpret configuration, prefix limit, reset reason and current state together. Before sharing any running-config, redact passwords and stored hashes/encrypted authentication values.

## Sources and files

Primary source: [BGP LU analysis conversation](https://chatgpt.com/c/6b0cfba6-73f0-83e8-8e61-fbdb3779000b). Message IDs in outputs provide traceability; conversation access depends on the account. Documented on 2026-12-06.

- [Complete historical CLI for this lab](outputs/historical-cli.txt): sanitized user-pasted messages only.
- [Structured message index](outputs/source-index.json).
- [Configurations and temporal coverage](configs/README.md).
- [Four complete current running-configs and diagnostics](../../09-Automation/snapshots/LAB27-29-2026-12-06/).
- [Reconstructed procedure, not show run](RECONSTRUCAO.md).

No previous assistant response was treated as collected output. Previously suggested commands are described as applied only when supported by CLI, current configuration or an explicit report, with provenance identified.
