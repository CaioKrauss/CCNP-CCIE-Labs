# Evidence provenance and limitations

## Recovery completed on 2026-12-03

The first summarized read of the BGP LU analysis conversation returned only five turns and no attachments. Opening the original conversation in the browser recovered real images and user messages containing CLI output. Their absence from the first read was an access limitation, not missing source material.

Source conversation: 6b0cfba6-73f0-83e8-8e61-fbdb3779000b. Message IDs in the logs provide traceability; access to the private conversation is not required to consult this lab's public files.

| File | Provenance |
| --- | --- |
| [BGP summary](evidence/chat-bgp-summary.txt) | ab17df43-4099-4002-bf96-2d17fb14a2c0; session active before service creation |
| [RT1 and xconnect UP](evidence/chat-evpn-control.txt) | cf7882ee-507f-46d4-9bb9-a53ab42018cc; both PEs |
| [Ping 0/5](evidence/chat-ping-r1.txt) | 681a025c-cd43-4bf0-b9a5-b4713846dddd |
| [EVPN counters](evidence/chat-evpn-counters.txt) | 21e0d4b7-d1b0-4a8d-835d-8d0a4fa406be |
| [EVPN before rewrite](evidence/chat-evpn-before-rewrite.txt) | f5be590e-7e47-43c0-9532-6575327c9c1b |
| [Interfaces and ARP](evidence/chat-access-interfaces.txt) | Three messages identified in the file |
| [R1 ARP](images/01-arp-r1.png) | First Wireshark attachment in the troubleshooting sequence |
| [VLAN 260](images/02-dot1q-vlan260.png) | Second attachment, tag detail |
| [Filtered ARP](images/03-arp-filtrado-vlan260.png) | Third attachment; message c8bbaa55-b114-4934-a1ef-f50773ddd01f; capture location corrected by the user |

The chat-* logs transcribe user-pasted outputs; chat interface labels were omitted. These are not new command executions. Images are binary copies of the original downloads. The *-live-cli.txt and *-history-cli.txt logs and four .cfg files were collected directly from EVE-NG consoles on 2026-12-02, 22:56–22:57 America/Sao_Paulo, already in the LDP stage.

## Reports do not replace raw captures

After the third screenshot, the user corrected the link and reported no core traffic, specifying the XR1–XR2 link. The user then reported checking R2–XR2 and finding no packets. After the alternate LDP test, the user reported the same result. These statements are translated summaries of user reports, not simulated CLI outputs.

## Remaining limitations

- No PCAP/PCAPNG was recovered; screenshots cannot rerun filters or prove absence of all packets on every link.
- The four complete running-configs represent the LDP stage. The EVPN stage is documented through real commits and historical outputs, without fabricating a retrospective full backup.
- CLI identifies IOS XRv Series 6.3.1/PID IOSXRV; the template and disk file on the EVE-NG host were not inspected.
- No successful CE–CE validation or comparison with another platform was performed. Control plane validated; data plane not validated. The IOS XRv forwarding limitation remains a supported hypothesis, not an exclusively proven cause.
