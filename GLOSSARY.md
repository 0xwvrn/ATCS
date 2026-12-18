# ATCS

Adaptive traffic control: cameras observe intersection approaches, perception turns them into demand telemetry, and a controller (Python reference, C++ on the ESP32-S3) allocates green time.

## Language

**Approach**:
One direction of arrival into the intersection, identified as N, S, E or W.
_Avoid_: Leg (code uses `leg` as the field name only), arm

**Approach stream**:
The camera feed of one **Approach**, carrying everything needed to turn it into one **Observation** per frame: capture, tracking, queue and inflow estimation.
_Avoid_: Camera, feed, channel

**Observation**:
One telemetry-ready reading of an **Approach** (queue, PCU, tail distance, inflow, arrival rate) plus whether it is fresh.
_Avoid_: Reading, sample, packet (a packet is its wire form)

**Queue**:
Stationary vehicles connected to the stop line within the camera corridor.
_Avoid_: Backlog

**Inflow**:
Moving vehicles approaching the **Queue**, counted in PCU.
_Avoid_: Arrivals (arrivals are the cumulative count)

**PCU**:
Passenger Car Unit, the IRC weight that converts a vehicle class into equivalent cars.
_Avoid_: Weight, load

**Regime**:
The congestion mode (delay-minimum, congestion-control, balanced-control) that MODERATO selects automatically or an operator overrides.
_Avoid_: Mode (the dashboard's "congestion mode" is the operator's choice of regime)
