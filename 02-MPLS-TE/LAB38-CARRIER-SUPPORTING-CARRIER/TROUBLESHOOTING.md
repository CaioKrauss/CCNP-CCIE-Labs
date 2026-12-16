# LAB 38 — Why the labeled path failed

[Lab overview](README.md) · [R1](outputs/R1.txt) · [XR1](outputs/XR1.txt) · [XR2](outputs/XR2.txt) · [R2](outputs/R2.txt)

**Open issue.** The strongest evidence is on XR2. The router resolved the directly connected CE neighbor and installed the BGP route, yet CEF selected a drop adjacency for the destination behind that neighbor. The following timeline uses 16 December 2026 UTC device times where available. Command blocks describing changes are historical proposals. The original device responses are in the linked text files.

## 1. Check the CLI hierarchy · 06:06:48

The [XR1 help output](outputs/XR1.txt) was taken under the existing LAB37-A BGP VRF. The IPv4 family list included unicast but omitted labeled-unicast. This was a context check. It did not establish a platform restriction. No change to LAB37-A is shown.

The follow-up proposal was to inspect `allocate-label ?` under IPv4 unicast and `address-family ipv4 ?` under a disposable neighbor (192.0.2.38). No result for that probe was supplied. The actual [XR1](configs/XR1.cfg) and [XR2](configs/XR2.cfg) configurations confirm the working hierarchy in LAB38-CSC. Label allocation belongs under the VRF unicast family and LU activation under the CE neighbor.

## 2. Confirm route and label exchange · 06:09 UTC

Run the recorded PE checks in this order to correlate the same /32 across tables.

```cisco
show bgp vrf LAB38-CSC summary
show bgp vrf LAB38-CSC ipv4 unicast
show route vrf LAB38-CSC
show mpls forwarding
```

Both PEs learned a local CE route and imported the remote site through the opposite PE. The generic VRF summaries alone do not establish LU session state. The later XR2 LU-specific summary shows 10.38.24.2 in AS 65102 with two received prefixes. The CE label tables and PE forwarding entries independently demonstrate label distribution.

On R1 and R2 the initial checks were `show ip bgp labels`, `show mpls forwarding-table` and `show ip cef <remote-loopback> detail`. A generic CE BGP summary was requested but is absent from the supplied CLI.

## 3. Reject the initial false positive

[R1](outputs/R1.txt) learned label 24027 via 10.38.13.2. [R2](outputs/R2.txt) learned 24020 via 10.38.24.1. Both also had an unlabeled path. The local label 26 on each router is independent. Its initial forwarding entry said `No Label` and pointed to the physical interface. CEF used 10.0.13.2 and 10.0.24.1 respectively. Both 10/10 pings therefore exercised the existing global path.

### Path preference change · retained

The proposal used CE-local BGP weight to preserve existing sessions. Both [R1](configs/R1.cfg) and [R2](configs/R2.cfg) retain weight 500. The soft refresh commands were proposed, with no execution transcript. Filtering LAB38 prefixes on older sessions was discussed as an alternative. No such filter was demonstrated.

```cisco
conf t
router bgp 65101
 address-family ipv4
  neighbor 10.38.13.2 weight 500
 exit-address-family
end
clear ip bgp 10.38.13.2 soft in
```

```cisco
conf t
router bgp 65102
 address-family ipv4
  neighbor 10.38.24.1 weight 500
 exit-address-family
end
clear ip bgp 10.38.24.1 soft in
```

R1 then showed `recursive via 10.38.13.2 label 24027`, attached to FastEthernet0/0.380. The LFIB mapped 26 to 24027. The source-specific ping now returned **0/10**. R2's corresponding post-change CEF, LFIB and ping results are missing.

## 4. Trace the forward path · 06:12–06:13 UTC

| Check | Recorded observation | Diagnostic significance |
| --- | --- | --- |
| [XR2 interface](outputs/XR2.txt), 06:12:22 | Gi0/0/0/1.380 enabled for MPLS, VLAN 380, LAB38-CSC, 10.38.24.1/30 | The subinterface exists in the expected VRF. LDP shows No while Enabled shows Yes. |
| [XR1 ingress](outputs/XR1.txt), 06:12:41 | MPLS enabled, 24027 → 24018, 20 packets and 2,080 bytes switched | The ingress entry handled traffic. Its cumulative counter cannot identify individual echoes. |
| XR1 CEF | Recursion via 2.2.2.2, next hop 10.0.12.2 on Gi0/0/0/0, imposed stack `{ImplNull 24018}` | The expected core label is 24018. No packet capture proves the on-wire stack. |
| [XR2 egress](outputs/XR2.txt), 06:13:04 | 24018 → Pop via 10.38.24.2, blank outgoing interface, zero packets, MTU 0 | The LFIB has a label binding but shows no successful switching for that entry. |
| XR2 destination CEF | 10.38.2.2/32 via 10.38.24.2/32, `recursive, bgp-ext`, `unresolved`, `Unknown ... drop` | The destination has no usable resolved forwarding path in this sample. |

The expected reverse mapping is 24020 → 24029 → Pop. Detailed counter checks for 24020 on XR2 and 24029 on XR1 were proposed. No paired reverse-path trace was supplied.

## 5. Temporary next-hop host routes · 06:14 UTC

The proposed experiment pinned each CE next hop to its tagged link. The commands below show the proposed addition and removal for each PE. No historical commit transcript confirms either installation.

### XR2

```cisco
configure
router static
 vrf LAB38-CSC
  address-family ipv4 unicast
   10.38.24.2/32 GigabitEthernet0/0/0/1.380 10.38.24.2
commit
```

```cisco
configure
router static
 vrf LAB38-CSC
  address-family ipv4 unicast
   no 10.38.24.2/32 GigabitEthernet0/0/0/1.380 10.38.24.2
commit
```

### XR1

```cisco
configure
router static
 vrf LAB38-CSC
  address-family ipv4 unicast
   10.38.13.1/32 GigabitEthernet0/0/0/1.380 10.38.13.1
commit
```

```cisco
configure
router static
 vrf LAB38-CSC
  address-family ipv4 unicast
   no 10.38.13.1/32 GigabitEthernet0/0/0/1.380 10.38.13.1
commit
```

At 06:14:04 XR2 returned `%Prefix not found or IP is not running. VRF LAB38-CSC.` for 10.38.2.2/32. The label 24018 query printed no entry. This transient observation followed the proposal. Its cause is unproven. Neither later running configuration contains the proposed host route. The empty LAB38-CSC static contexts do not establish the exact change sequence.

## 6. Separate neighbor resolution from destination recursion

```cisco
show bgp vrf LAB38-CSC ipv4 labeled-unicast summary
show route vrf LAB38-CSC
show cef vrf LAB38-CSC 10.38.24.2 detail
show arp vrf LAB38-CSC
show running-config router bgp
```

At 06:14:36–37, [XR2](outputs/XR2.txt) showed the route back in the RIB at distance 20 via 10.38.24.2. CEF for **10.38.24.2** showed a local adjacency on Gi0/0/0/1.380 and ARP showed a dynamic entry. At 06:15:06 CEF for **10.38.2.2/32** still showed unresolved recursion and drop. A resolved neighbor alone did not make the BGP destination usable.

## 7. Temporary connected redistribution · 06:15 UTC

The next proposal introduced connected routes into the VRF BGP family on both PEs. This changes the advertised route set and was intended only as a diagnostic experiment.

```cisco
configure
router bgp 65000
 vrf LAB38-CSC
  address-family ipv4 unicast
   redistribute connected
commit
```

```cisco
show cef vrf LAB38-CSC 10.38.2.2/32 detail
show mpls forwarding vrf LAB38-CSC
```

At 06:15:48–49 the XR2 LFIB included aggregate label 24022 and a new 10.38.13.0/30 entry with 24023 → 24033. This is consistent with a change in route distribution. It does not prove that both proposed commits ran. Destination CEF remained at version 24 with `unresolved` and `drop`. The suggested five-probe ping has no recorded result.

The proposed cleanup on both PEs was:

```cisco
configure
router bgp 65000
 vrf LAB38-CSC
  address-family ipv4 unicast
   no redistribute connected
commit
```

The later snapshots show no connected redistribution under either LAB38-CSC BGP family. Other VRFs retain their own settings. No operational retest after cleanup was supplied.

## 8. Remaining uncertainty

An IOS XRv 6.3.1 forwarding limitation is one hypothesis. The record contains no confirmed defect identifier, comparative image test or packet trace. The observed CEF failure is reproducible across the recorded XR2 samples. The exact packet loss location and any independent return-path failure remain unproven.

For a future controlled retest, first record both CE CEF choices and the PE label bindings again. Labels can change. Compare counters before and after a single source-specific probe series in each direction. Capture the core and CE-facing links to distinguish an ingress loss from an egress recursion failure. Repeat on a second image with equivalent policies before attributing the behavior to the platform.
