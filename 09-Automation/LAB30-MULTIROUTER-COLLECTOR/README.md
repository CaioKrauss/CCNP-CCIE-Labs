# LAB 30 — Collecting CLI from four EVE-NG routers with Python

On 7 December 2026 I worked on a problem I kept running into while documenting these labs. A console could accept the connection and still leave me with half a command response. I also had two old port numbers in the script.

## What I changed

I corrected the port mapping and adjusted how the collector waited for the router prompt. My EVE-NG console host was `192.168.238.128`.

| Router | Platform | Corrected console port |
| --- | --- | ---: |
| R1 | IOS 7200 | 32769 |
| XR1 | IOS XRv 6.3.1 | 32777 |
| XR2 | IOS XRv 6.3.1 | 32778 |
| R2 | IOS 7200 | 32770 |

I used Python and `telnetlib3` to disable paging, run several show commands and save timestamped text files. I counted successes and failures per router. I also tried NETCONF on XR1, but I couldn’t reach `192.168.238.130:830`.

## What I could verify afterward

I recorded **4/4 routers** with `coletor_lab30_ajustado.py`. I don’t have that final version, its terminal log or the Windows `outputs/30` directory in this archive. I can’t reproduce that result from the copy below.

The [historical collector](coletor_multirroteador_eve_v2_historical.py) still uses 32776 for R1 and 32779 for R2. I kept its original logic so it’s clear where the port mismatch came from.

When I review a capture now, I look for the expected hostname, the end of the output and the prompt returning after the command. I also check for paging or truncation before counting a router as complete.

[My earlier automation notes](../README.md) · [6 December snapshot](../snapshots/LAB27-29-2026-12-06/README.md). That snapshot predates this run.
