# EVPN / VXLAN

I used VLAN 260 to compare EVPN VPWS with LDP VPWS. I could bring the xconnect up both ways, but I still couldn’t get a reply between the CEs. That brought me back to ARP and the access links.

## Recorded lab

- [LAB 27 — EVPN VPWS on IOS XRv 6.3.1](LAB26-EVPN-VPWS/README.md) — R1–XR1–XR2–R2, VLAN 260, historical EVPN configuration recovered from real commits, four current running-configs and live LDP xconnect evidence. **Control plane validated; data plane not validated.** Three original Wireshark images and historical EVPN operational logs are included, with provenance and hashes.

I used Ethernet over MPLS here. I’m saving VXLAN and VNIs for a separate fabric lab.
