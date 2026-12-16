# Quality of Service — Lab Results

My first QoS test left me with a packet marked EF and a voice class showing zero matches. I kept the packet captures next to the policy counters so I could see exactly what each one told me.

## What I want to test

I want to understand which packets match each class and what happens to them under congestion.

## What I will record

Traffic offered, class-map/policy counters, queue drops and receiver behavior before/after load.

**What I will not assume:** A configured policy does not prove traffic matched it; RSVP bandwidth is not QoS shaping.

When I run this lab, I will link the real configs, CLI outputs and results here. I will use my [short lab template](../LAB-TEMPLATE.md).

## Documented lab

- [LAB 28 — MPLS QoS](LAB27-MPLS-QOS/): real DSCP0/EF46/TC5 screenshots, XRv NetIO failure and zero IOS voice-class counters. Policy remarking and causal DSCP→TC mapping remain unproven.

