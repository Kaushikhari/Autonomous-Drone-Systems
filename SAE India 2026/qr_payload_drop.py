#!/usr/bin/env python3

import cv2
from gpiozero import Servo
from time import sleep, time
from datetime import datetime
import os
from pyzbar import pyzbar

# =====================================================
# CONFIGURATION
# =====================================================
CAMERA_DEVICE = "/dev/video0"
SERVO_GPIO = 18
DROP_DELAY = 10          # seconds after QR detection
CAMERA_BOOT_DELAY = 8   # seconds (IMPORTANT for boot)

LOG_DIR = "/home/nexusmr/mission_logs"
LOG_FILE = os.path.join(LOG_DIR, "payload_drop_log.txt")
os.makedirs(LOG_DIR, exist_ok=True)

# =====================================================
# LOGGING
# =====================================================
def log_event(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f:
        f.write(f"[{ts}] {msg}\n")
    print(msg)   # goes to drone_stdout.log via systemd

log_event("========== SYSTEM BOOT ==========")
log_event("Mission script starting")

# =====================================================
# SAFETY: WAIT FOR CAMERA + SYSTEM
# =====================================================
log_event(f"Waiting {CAMERA_BOOT_DELAY}s for camera initialization")
sleep(CAMERA_BOOT_DELAY)

# =====================================================
# SERVO SETUP (SAFE LOCK)
# =====================================================
servo = Servo(
    SERVO_GPIO,
    min_pulse_width=0.7/1000,
    max_pulse_width=2.3/1000
)

log_event("Locking servo at startup")
servo.min()
sleep(2)

# =====================================================
# CAMERA SETUP
# =====================================================
cap = cv2.VideoCapture(CAMERA_DEVICE, cv2.CAP_V4L2)

if not cap.isOpened():
    log_event("ERROR: Camera failed to open")
    exit(1)

log_event("Camera opened successfully")

# =====================================================
# MISSION STATE VARIABLES
# =====================================================
qr_detected = False
payload_dropped = False
drop_time = None
qr_data = ""

# =====================================================
# MAIN LOOP
# =====================================================
log_event("Entering QR scan loop")

while True:
    ret, frame = cap.read()

    if not ret or frame is None:
        log_event("WARNING: Camera frame not received")
        sleep(0.2)
        continue

    decoded = pyzbar.decode(frame)

    # -----------------------------------------------
    # QR DETECTION
    # -----------------------------------------------
    for qr in decoded:
        if not qr_detected:
            qr_detected = True
            qr_data = qr.data.decode("utf-8")
            drop_time = time() + DROP_DELAY

            log_event(f"QR DETECTED: {qr_data}")
            log_event(f"Payload drop scheduled in {DROP_DELAY} seconds")

    # -----------------------------------------------
    # PAYLOAD DROP LOGIC (RUNS ONCE)
    # -----------------------------------------------
    if qr_detected and not payload_dropped:
        remaining = int(drop_time - time())

        if remaining > 0:
            log_event(f"Countdown: {remaining}s")
            sleep(1)
        else:
            log_event("DROP TIME REACHED")

            # ---- SERVO ACTION SEQUENCE ----
            log_event("Opening servo (DROP)")
            servo.max()
            sleep(2)

            log_event("Centering servo")
            servo.mid()
            sleep(2)

            log_event("Closing servo (LOCK)")
            servo.min()
            sleep(2)

            payload_dropped = True
            log_event("PAYLOAD DROP COMPLETED")

            break   # exit loop after mission

    sleep(0.05)

# =====================================================
# CLEANUP
# =====================================================
cap.release()
log_event("Camera released")
log_event("MISSION COMPLETE")