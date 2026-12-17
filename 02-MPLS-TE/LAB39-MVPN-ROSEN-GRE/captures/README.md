# Wireshark evidence — 17 December 2026

I kept all five uploaded screenshots byte for byte, including the overlapping views of the inner header. The filenames below describe what I can read in each image. I have screenshots rather than a raw capture file, so I can't replay the trace or infer a physical capture interface from these crops.

## 1. Two requests

![Frames 32 and 33](01-echo-pair.png)

Frames 32 and 33 appear at 30.411577 and 30.411599 seconds, 22 microseconds apart. Both are Echo Requests with ICMP ID `0x0003`, sequence `0/0` and a displayed frame length of 138. Their decoded inner TTLs are 254 and 253. The matching identifier here is the ICMP ID. The IPv4 Identification field below is a separate value.

## 2. Customer datagram

![Customer total length and Identification](02-inner-ipv4.png)

10.39.1.1 → 239.39.1.1, IPv4 length 100, ID `0x000f`, protocol 1.

## 3. Provider envelope

![Outer header with the GRE layer expanded in the protocol tree](03-outer-gre.png)

1.1.1.1 → 239.39.0.1, IPv4 length 124, header length 20, protocol 47, TTL 255. The tree shows GRE followed by the original customer address pair. I used the IP total lengths to calculate the overhead.

## 4–5. Comparing the inner headers

| Inner TTL 254 | Inner TTL 253 |
| --- | --- |
| ![TTL 254 and checksum 0xc139](05-inner-ttl254.webp) | ![TTL 253 and checksum 0xc239](04-inner-ttl253.png) |
| ID 0x000f · checksum 0xc139 | ID 0x000f · checksum 0xc239 |

Wireshark shows checksum validation disabled. I transcribed the displayed values. Their difference is consistent with one TTL decrement.

[Back to the investigation](../TROUBLESHOOTING.md) · [Lab overview](../README.md)
