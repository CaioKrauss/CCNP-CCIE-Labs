# LAB 28 — BGP RPKI Route Origin Validation

**Result: AS65101 origin Valid on XR1; AS65102 origin Invalid on XR2; LAB28-RPKI-IN removed the invalid path and preserved the path through XR1 while the eBGP session remained Established.** This is LAB28 RPKI/ROV. BGP PIC was removed from the proposed sequence and is not republished as LAB28.

## Purpose and operation

ROV compares the prefix, maximum length and origin AS against authorized records. It does not validate the entire AS-PATH. This lab used a static local record, not an ROA published through an RIR or an RTR session with an external validator. The origin-validation model is described in [RFC 6811](https://www.rfc-editor.org/rfc/rfc6811.html).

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

## 1. Static record on both XRs

```text
router bgp 65000
 rpki route 198.51.100.0/24 max 24 origin 65101
```

The user pasted this line in XR1's complete BGP section and in XR2's `show running-config router bgp 65000 | include rpki` output. Current snapshots confirm both. Max24 authorizes the /24 for AS65101; it does not authorize the same /24 originated by AS65102.

The [complete historical XR1 BGP section](configs/XR1-bgp-historical.txt) is preserved verbatim: router-id, RPKI, multipath-relax, additional-paths/LAB19-ADDPATH, network203.0.113.24/32, LAB23-ALLOC, IPv4/vpnv4/EVPN/FlowSpec AFs, neighbors 2.2.2.2 and 10.0.13.1, and SRTE-LAB/INTER-AS-LAB VRFs. **This is the complete pasted router bgp section, not a complete device show running-config.** External policy definitions are not included in that command; the current snapshot provides additional context.

## 2. Actual diagnostic sequence

| Historical stage (December 4 UTC) | Evidence | Interpretation |
|---|---|---|
| 04:12–04:13 XR1 | `Origin-AS validity: valid`, `V*>`, AS65101 | Authorized origin observed |
| 04:14 R2 | 198.51.100.0/24 local and advertised to 10.0.24.1 | Advertisement origination confirmed |
| 04:14:43 XR2 | Established, `eBGP neighbor with no inbound or outbound policy; defaults to 'drop'` | Missing policy blocked advertisements; this was not yet RPKI rejection |
| 04:15:59 XR2 | AS65102 with `Origin-AS validity: not-found`, `N*>` | Local record not yet available on XR2 at this stage |
| 04:16:29 XR2 | `I*>` via 10.0.24.2, AS65102 | Invalid but still best; validation does not equal rejection |
| 04:17:26 XR2 | 1 path, AS65101 via 1.1.1.1 | Invalid path removed after filtering |
| 04:17:27 XR2 | Established, LAB28-RPKI-IN, 0 accepted, By policy: 1 | Filter applied without bringing down the peering |

Lowercase `valid` in an ordinary BGP path description is not equivalent to RPKI Valid. For RPKI, use `Origin-AS validity` or V/I/N codes. Final XR2 output preserves AS65101 through XR1 but does not explicitly print V for that iBGP path; explicit Valid evidence was obtained on XR1.

## 3. Inbound RPL on XR2

The body below is an **excerpt from the collected current configuration**, consistent with the policy suggested in the conversation and the policy name attached in historical output:

```text
route-policy LAB28-RPKI-IN
  if validation-state is invalid then
    drop
  else
    pass
  endif
end-policy
```

Neighbor attachment:

```text
router bgp 65000
 neighbor 10.0.24.2
  address-family ipv4 unicast
   route-policy LAB28-RPKI-IN in
```

Invalid is dropped; other states pass through the else branch. Preservation of the AS65101 path and rejection of AS65102 were observed. No separate NotFound-prefix test was performed after applying the policy; its acceptance is inferred from configuration, not a measured traffic result.

## 4. Result and limitations

The last historical prefix detail has `Paths: (1 available, best #1)`, AS65101 and next-hop1.1.1.1. Neighbor10.0.24.2 remained Established and the policy-denial count reached 1. The cumulative total of two denied prefixes included an earlier `No policy: 1` event; do not attribute both to RPKI.

External validator/RTR, expiration/refresh, cache failure, maxLength with a more-specific announcement and BGPsec were not tested. No data-plane measurement was made for this /24. Current collection preserves the filter and static record but remains separate from historical transitions.

## Review commands

```text
show running-config router bgp 65000
show running-config route-policy LAB28-RPKI-IN
show bgp origin-as validity
show bgp ipv4 unicast 198.51.100.0/24 detail
show bgp neighbors 10.0.24.2
show ip bgp 198.51.100.0
show ip bgp neighbors 10.0.24.1 advertised-routes
```

The last two commands are for R2 IOS. First confirm advertisements and eBGP policies, then the local record and origin state, and finally acceptance/rejection. An Established session alone does not prove prefix acceptance.

## Sources and files

Primary source: [BGP LU analysis conversation](https://chatgpt.com/c/6b0cfba6-73f0-83e8-8e61-fbdb3779000b). Message IDs in outputs provide traceability; conversation access depends on the account. Documented on 2026-12-06.

- [Complete historical CLI for this lab](outputs/historical-cli.txt): sanitized user-pasted messages only.
- [Structured message index](outputs/source-index.json).
- [Configurations and temporal coverage](configs/README.md).
- [Four complete current running-configs and diagnostics](../../09-Automation/snapshots/LAB27-29-2026-12-06/).
- [Reconstructed procedure, not show run](RECONSTRUCAO.md).

No previous assistant response was treated as collected output. Previously suggested commands are described as applied only when supported by CLI, current configuration or an explicit report, with provenance identified.
