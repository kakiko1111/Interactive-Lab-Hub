#!/usr/bin/env python3
"""
Dr. Simi: servo zero + dispense test (Raspberry Pi 5, SG90 / MS18)

Wiring (servo cable -> Pi header):
  brown  -> GND     (physical pin 6)
  red    -> 5V      (physical pin 2)
  orange -> GPIO18  (physical pin 12)

Usage:
  python3 servo_test.py 0          # move to 0 deg (load position) and hold until Ctrl+C
  python3 servo_test.py 90         # move to 90 deg (drop position)
  python3 servo_test.py test 20    # dispense test: 0 -> 90 -> 0, repeated 20 times
"""
import sys
from time import sleep
from gpiozero import AngularServo

PIN = 18
LOAD, DROP = 0, 90      # if your disc turns the wrong way, swap these: LOAD, DROP = 90, 0

servo = AngularServo(
    PIN,
    min_angle=0, max_angle=180,
    min_pulse_width=0.0005,   # SG90-type servos: ~0.5 ms = 0 deg
    max_pulse_width=0.0024,   # ~2.4 ms = 180 deg
)

def go(angle, wait=0.6):
    servo.angle = angle
    sleep(wait)

try:
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(0)

    if sys.argv[1] == "test":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 20
        go(LOAD, 1.0)
        for i in range(1, n + 1):
            go(LOAD, 0.8)   # pocket under the tube, a pill drops in
            go(DROP, 0.8)   # pocket over the exit, the pill drops out
            print(f"cycle {i}/{n}")
        go(LOAD)
        print("done")
    else:
        angle = float(sys.argv[1])
        go(angle, 1.0)
        print(f"servo at {angle:g} deg. Attach the horn now. Press Ctrl+C when finished.")
        while True:
            sleep(1)
except KeyboardInterrupt:
    pass
finally:
    servo.detach()   # stop the signal so the servo doesn't buzz
