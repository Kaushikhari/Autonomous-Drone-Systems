# SAE India 2026 – QR Based Payload Drop (Companion Computer)

This project was developed for the SAE Southern Division drone competition.

The objective of this module is simple:

Detect a QR code → validate → wait → trigger payload drop.

---

## What This Code Does

This script runs on a Raspberry Pi connected to a camera and servo.

Mission pipeline:

1. Boot system
2. Wait for camera readiness
3. Lock servo in safe position
4. Continuously scan for QR code
5. When detected → start countdown
6. After delay → actuate servo
7. End mission

The system is fully event logged for debugging and validation.

---

## What This Code DOES NOT Do

This is **NOT** a full drone autonomy stack.

It does not handle:

- Arming / disarming
- Takeoff or landing
- Waypoint navigation
- Return To Launch (RTL)
- MAVLink mission control
- Communication with flight controller
- PyMAVLink / DroneKit integration

Those must be implemented separately.

This module only focuses on:

👉 onboard perception  
👉 decision timing  
👉 payload actuation  

---

## Why This Separation Exists

During the competition we prioritized stabilizing the
computer vision + actuation pipeline.

Full flight integration requires heavy:

- mission planning
- safety validation
- real flight hours

which were outside the scope of this implementation phase.

---

## Hardware Used

- Raspberry Pi
- USB camera
- Servo motor (GPIO)

---

## Logging

Every action is recorded.

Example available in:

`sample_logs/successful_run.txt`

---

## Future Improvements

Next versions will include:

- MAVLink trigger from autopilot
- position-based validation
- altitude confirmation
- multi-detection filtering
- better state machine design
- simulation testing before field deployment

---

## My Role

I worked on:

- Raspberry Pi setup
- QR detection pipeline
- timed drop logic
- servo control
- system logging

---

This project became a strong foundation for building
more reliable autonomous delivery systems in future competitions.
