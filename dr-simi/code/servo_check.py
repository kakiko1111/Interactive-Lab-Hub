#!/usr/bin/env python3
"""
Dr. Simi: zero + rotation check after re-assembly (Raspberry Pi 5, SG90 / MS18)

Wiring: brown -> GND (pin 6), red -> 5V (pin 2), orange -> GPIO18 (pin 12)

Run:
  python3 servo_check.py          # full check, 5 fast cycles at the end
  python3 servo_check.py 20       # full check, 20 fast cycles at the end

Steps:
  1. Move to 0 deg and hold. Check the disc pocket is under the tube (left).
  2. Slow sweep 0 -> 90 -> 0 in small steps. Watch and listen for rubbing or sticking.
  3. Normal-speed cycles 0 -> 90 -> 0 (the real dispense motion).
"""
import sys
from time import sleep
from gpiozero import AngularServo

PIN = 18
LOAD, DROP = 0, 90          # if the disc turns the wrong way, swap: LOAD, DROP = 90, 0
STEP_DEG, STEP_WAIT = 5, 0.15

servo = AngularServo(PIN, min_angle=0, max_angle=180,
                     min_pulse_width=0.0005, max_pulse_width=0.0024)

def go(angle, wait=0.6):
    servo.angle = angle
    sleep(wait)

def slow(a, b):
    step = STEP_DEG if b > a else -STEP_DEG
    for ang in range(a, b + step, step):
        servo.angle = ang
        print(f"  {ang:3d} deg", end="\r")
        sleep(STEP_WAIT)
    print()

def ask(msg):
    return input(msg + " [Enter = yes, n = stop] ").strip().lower() != "n"

try:
    cycles = int(sys.argv[1]) if len(sys.argv) > 1 else 5

    print("STEP 1: moving to LOAD position (0 deg)")
    go(LOAD, 1.0)
    if not ask("Is the disc pocket right under the tube opening (left side)?"):
        print("Stop here. Take the disc off, re-seat the horn one tooth over, and run again.")
        sys.exit(0)

    print("STEP 2: slow sweep. Watch the disc and listen for rubbing.")
    slow(LOAD, DROP)
    if not ask("At 90 deg, is the pocket over the exit hole (front)? Did it turn smoothly?"):
        print("If it turned the wrong way: swap LOAD/DROP at the top of this file.")
        print("If it rubbed or stuck: loosen the 4 corner screws a little, or adjust the spacers.")
        go(LOAD); sys.exit(0)
    slow(DROP, LOAD)

    print(f"STEP 3: {cycles} normal-speed cycles. Put pills in the tube now if you want to test dispensing.")
    input("Press Enter to start...")
    for i in range(1, cycles + 1):
        go(LOAD, 0.8)
        go(DROP, 0.8)
        print(f"  cycle {i}/{cycles}")
    go(LOAD)
    print("Done. Disc is back at LOAD (0 deg).")

except KeyboardInterrupt:
    print("\nStopped.")
finally:
    servo.detach()
