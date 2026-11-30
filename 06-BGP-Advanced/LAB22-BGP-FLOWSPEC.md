# LAB 22 — BGP FlowSpec

## Result and evidence limits

**Control plane validated. Data-plane drop NOT demonstrated. Local installation is unsupported on the tested XRv 6.3.1 image.**

I validated an IPv4 FlowSpec rule originated by XR1 and received by XR2 in AS65000: destination **198.51.100.77/32**, protocol **UDP (17)**, destination port **53**, action **Traffic-rate: 0 bps**.

The original user CLI is preserved separately from a fresh collection on **2026-11-30, approximately 01:03–01:05 America/Sao_Paulo**. Router CLI timestamps remain in UTC. Four current running-configs were collected, reviewed and persistence verified. No FlowSpec rule was changed and the failed local-install operation was not repeated.

## Topology and actual configuration

R1 (AS65101) → XR1 (AS65000, 1.1.1.1) → XR2 (AS65000, 2.2.2.2) → R2 (AS65102). XR1 is the rule originator; XR2 receives it over iBGP. R1/R2 snapshots preserve the surrounding lab topology; they do not establish FlowSpec enforcement.

[Current snapshots, raw CLI and persistence responses](evidencias/LAB22-FLOWSPEC-2026-11-30/)

The reviewed XR1 running-config contains:

```text
class-map type traffic match-all LAB22-UDP53
 match destination-address ipv4 198.51.100.77 255.255.255.255
 match protocol udp 
 match destination-port 53 
 end-class-map
policy-map type pbr LAB22-FS-DROP
 class type traffic LAB22-UDP53 
  drop
 ! 
 class type traffic class-default 
 ! 
 end-policy-map
flowspec
 address-family ipv4
  service-policy type pbr LAB22-FS-DROP
```

Both XRs configure IPv4 FlowSpec globally in BGP and under their mutual neighbor. XR1 applies PASS-ALL inbound/outbound in that AF. XR2 applies PASS-ALL inbound and LAB22-DROP-OUT outbound; the latter is a BGP advertisement policy containing drop, **not proof of packet discard**. XR2 has no committed local-install configuration. Prior RR, ADD-PATH, RTBH, VPN and SR configuration remains in the full snapshots.

## What I observed

| Check | Real evidence | Conclusion |
|---|---|---|
| AF negotiation, both XRs | Address family IPv4 Flowspec: advertised and received | Negotiated; fresh neighbor outputs independently confirm the user's report |
| XR1 BGP | `*> Dest:198.51.100.77/32,Proto:=17,DPort:=53/96` | Locally originated valid/best rule |
| XR1 FlowSpec | `Actions      :Traffic-rate: 0 bps  (policy.1.LAB22-FS-DROP.LAB22-UDP53)` | Action generated |
| XR1 neighbor | FlowSpec Prefix advertised 1 | Advertisement confirmed in fresh collection |
| XR2 BGP | `*>iDest:198.51.100.77/32,Proto:=17,DPort:=53/96` | Internal valid/best rule received |
| XR2 summary | Neighbor 1.1.1.1, St/PfxRcd 1 | One received prefix |
| XR2 manager | `% FlowSpec is not running.` | Local processing/enforcement not established |
| XR2 local install | Commit rejected: FS MGR: Not supported | Unsupported on this tested image |
| Packet drop | No traffic/counter evidence | NOT demonstrated |

The XR1 St/PfxRcd value 0 counts received routes; it does not contradict its advertisement of one rule. The /96 suffix is retained exactly as displayed by BGP; the destination match remains /32.

## Troubleshooting history

### XR1 first policy attempt

The user reports the first policy-map attempt failed with:

```text
policy-lib resource not available Null-object
```

After creating the class-map and policy-map separately, the service-policy association worked, as reported by the user. The retrieved history includes the subsequent “foi” confirmation and the successful XR1 CLI; the earlier full failed policy-map transcript was not returned (no older cursor was available). Its error and sequence are preserved as **user-reported history**, not a fabricated complete CLI output. The fresh running-config independently confirms the final objects and association. No root cause beyond the observed/reported behavior is asserted.

### XR2 local installation rejection — original user CLI

```text
flowspec
 address-family ipv4
  local-install interface-all
!!% 'FlowSpec' detected the 'warning' condition 'FS MGR': Not supported
```

The original commit at 04:00:05 UTC failed as a pseudo-atomic operation; show configuration failed at 04:00:27 UTC identified the rejected item above. This supports the limitation of local install on **this XRv 6.3.1 lab image**, not a universal claim about all IOS XR platforms.

The original session still showed uncommitted changes. If that failed candidate remains in a configuration session, use `abort` to discard it; do not commit or retry local-install. During the fresh collection XR2 was in EXEC, and the later exclusive candidate check was empty. No pending candidate was found in that checked session and no abort was needed.

## Persistence and snapshot integrity

- XR1/XR2: running-config matched the reviewed snapshot before and after verification. Exclusive candidates were empty; commit returned **No configuration changes to commit**. No new commit ID or routing change.
- R1/R2: write memory returned **[OK]**; startup-config was collected and compared equal to reviewed running; running unchanged.
- R2's initial capture failed in user EXEC. The failed response is retained in R2-transcript.json; R2-retry-transcript.json contains the successful privileged read. The initial manifest is not the final outcome: final-verification.json records successful four-device completion.
- Snapshots are complete real configurations, not reconstructed minimal templates. SHA-256 values in the final verification cover the published file bytes.

## What I learned / review

1. AF negotiation, NLRI propagation, local installation and packet discard are separate checks.
2. Traffic-rate 0 on XR1 proves the generated action; it does not prove XR2 forwarded or dropped matching packets.
3. FlowSpec describes destination/protocol/port criteria; a BGP route-policy drop governs advertisements and must not be confused with the FlowSpec PBR action.
4. Preserve unsupported-feature errors as evidence. No traffic test, reload or repeated installation attempt was performed.

## Sources

- [Original conversation](https://chatgpt.com/c/6afbb8c6-3b30-83e8-ab14-6be459107b14): user CLI messages, IDs preserved in historical-user-cli.json.
- Current user request: earlier XR1 error and separate-object recovery sequence.
- Fresh device collection: XR1/XR2/R1/R2 snapshots, command transcripts and persistence responses in the linked evidence directory.
