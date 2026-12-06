#!/usr/bin/env python3
"""
Dr. Simi: one-gate prototype demo (PCA9685 servo board, servo on channel 0)

Run on the Pi:
  python3 demo_one_gate.py            # servo on channel 0
  python3 demo_one_gate.py 1          # servo on channel 1

Menu:
  Enter      dispense 1 pill
  3          dispense 3 pills (any number 1-9)
  s          schedule demo: runs the "prescription" below on a fast clock
  z          move to 0 deg (load position), e.g. after re-seating the disc
  q          quit
"""
import sys
import time
from datetime import datetime
from adafruit_servokit import ServoKit

CH = int(sys.argv[1]) if len(sys.argv) > 1 else 0
LOAD, DROP = 0, 90           # same values that worked in servo_check_hat.py
MOVE_WAIT = 0.7              # seconds for the disc to finish a move
SHAKE = True                 # small wiggle at the drop position to free a sticky pill

# Demo "prescription". delay_s = seconds after starting the schedule demo.
PRESCRIPTION = [
    {"name": "Vitamin C",  "pills": 1, "delay_s": 5},
    {"name": "Vitamin D",  "pills": 2, "delay_s": 15},
    {"name": "Iron",       "pills": 1, "delay_s": 25},
]

kit = ServoKit(channels=16)
servo = kit.servo[CH]
servo.set_pulse_width_range(500, 2400)
servo.actuation_range = 180

def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

def move(angle, wait=MOVE_WAIT):
    servo.angle = angle
    time.sleep(wait)

def dispense_one():
    move(LOAD)               # pocket under the tube, one pill falls in
    move(DROP)               # pocket over the exit, the pill falls out
    if SHAKE:
        step = -8 if DROP > LOAD else 8
        move(DROP + step, 0.15)
        move(DROP, 0.3)
    move(LOAD)

def dispense(n, label="Manual"):
    log(f"{label}: dispensing {n} pill{'s' if n > 1 else ''}")
    for i in range(1, n + 1):
        dispense_one()
        log(f"  pill {i}/{n} done")
    log(f"{label}: complete. Please take your medication.")

def schedule_demo():
    log("Schedule demo started. Today's prescription:")
    for item in PRESCRIPTION:
        print(f"    {item['name']:<10} {item['pills']} pill(s)  in {item['delay_s']} s")
    start = time.time()
    for item in sorted(PRESCRIPTION, key=lambda x: x["delay_s"]):
        while True:
            left = item["delay_s"] - (time.time() - start)
            if left <= 0:
                break
            print(f"    next: {item['name']} in {left:4.0f} s", end="\r")
            time.sleep(0.5)
        print(" " * 40, end="\r")
        log(f"Time for {item['name']}!")
        dispense(item["pills"], label=item["name"])
    log("All doses for today are done.")

try:
    log(f"Dr. Simi ready (servo channel {CH}). Moving to load position.")
    move(LOAD, 1.0)
    print(__doc__.split("Menu:")[1])
    while True:
        cmd = input("Dr. Simi > ").strip().lower()
        if cmd == "":
            dispense(1)
        elif cmd.isdigit() and 1 <= int(cmd) <= 9:
            dispense(int(cmd))
        elif cmd == "s":
            schedule_demo()
        elif cmd == "z":
            move(LOAD, 1.0); log("At load position (0 deg).")
        elif cmd == "q":
            break
        else:
            print("Enter = 1 pill, 1-9 = that many, s = schedule demo, z = zero, q = quit")
except KeyboardInterrupt:
    print()
finally:
    move(LOAD, 0.5)
    servo.angle = None
    log("Bye.")
