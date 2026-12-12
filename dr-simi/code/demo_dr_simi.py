#!/usr/bin/env python3
"""
Dr. Simi: three-gate demo (PCA9685 servo board). Settings live in dr_simi_config.py.

Run on the Pi:  python3 demo_dr_simi.py

Menu:
  0 / 1 / 2      dispense 1 pill from that gate
  0x3            dispense 3 pills from gate 0 (any gate, 1-30 pills)
  s              schedule demo (the SCHEDULE in dr_simi_config.py, on a fast clock)
  z              move every gate to its LOAD position
  q              quit
"""
import time
from datetime import datetime
from adafruit_servokit import ServoKit
from dr_simi_config import SERVOS, PULSE_MIN_US, PULSE_MAX_US, GATE_NAMES, SCHEDULE

MOVE_WAIT = 0.7
# Shaking: helps a pill drop flat into the pocket (LOAD) and fall out of it (DROP)
LOAD_SHAKES = 3        # small wiggles at the load position (0 = off)
DROP_SHAKES = 3        # wiggles at the drop position (0 = off)
SHAKE_DEG   = 8        # how far each wiggle goes, in degrees
SHAKE_WAIT  = 0.12     # seconds per wiggle half-step
LOAD_HOLD   = 0.6      # pause at LOAD after wiggling, so the next pill can drop into the pocket
DROP_HOLD   = 1.2      # pause at DROP after shaking, so the pill has time to fall out before the disc returns
APPROACH_OFFSET = 12   # stop this many degrees before DROP ...
APPROACH_SHAKES = 3    # ... and rock back and forth this many times (0 = off)
APPROACH_DEG    = 6    # how far each rock goes back, in degrees

kit = ServoKit(channels=16)
for ch in SERVOS:
    kit.servo[ch].set_pulse_width_range(PULSE_MIN_US, PULSE_MAX_US)
    kit.servo[ch].actuation_range = 180

def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

def move(ch, angle, wait=MOVE_WAIT):
    kit.servo[ch].angle = angle
    time.sleep(wait)

def release(ch):
    kit.servo[ch].angle = None      # stop holding, no buzzing

def wiggle(ch, center, offsets, times):
    for _ in range(times):
        for off in offsets:
            move(ch, center + off, SHAKE_WAIT)
        move(ch, center, SHAKE_WAIT)

def dispense_one(ch):
    load, drop = SERVOS[ch]
    toward = 1 if drop > load else -1          # direction from LOAD to DROP
    move(ch, load, 0.5)
    # settle: wiggle only toward DROP, so the servo never pushes past its LOAD end stop
    wiggle(ch, load, [toward * SHAKE_DEG], LOAD_SHAKES)
    move(ch, load, LOAD_HOLD)
    # approach: stop just before DROP and rock back and forth to free a pill that is catching
    if APPROACH_SHAKES:
        pre = drop - toward * APPROACH_OFFSET
        move(ch, pre, MOVE_WAIT)
        for _ in range(APPROACH_SHAKES):
            move(ch, pre - toward * APPROACH_DEG, SHAKE_WAIT)
            move(ch, pre, SHAKE_WAIT)
    move(ch, drop, MOVE_WAIT)
    # release: shake both ways around DROP
    wiggle(ch, drop, [-SHAKE_DEG, SHAKE_DEG], DROP_SHAKES)
    move(ch, drop, DROP_HOLD)
    move(ch, load, MOVE_WAIT)
    release(ch)

def dispense(ch, n):
    name = GATE_NAMES.get(ch, f"gate {ch}")
    log(f"{name}: dispensing {n} pill{'s' if n > 1 else ''}")
    for i in range(1, n + 1):
        dispense_one(ch)
        log(f"  {name} {i}/{n}")
    log(f"{name}: done. Please take your medication.")

def all_to_load():
    for ch, (load, _) in SERVOS.items():   # one at a time, easier on the power supply
        move(ch, load, 0.6)
        release(ch)
    log("All gates at LOAD.")

def schedule_demo():
    log("Today's prescription:")
    for t, ch, n in sorted(SCHEDULE):
        print(f"    in {t:3d} s   {GATE_NAMES.get(ch, ch):<10} x{n}")
    start = time.time()
    for t, ch, n in sorted(SCHEDULE):
        name = GATE_NAMES.get(ch, ch)
        while (left := t - (time.time() - start)) > 0:
            print(f"    next: {name} in {left:4.0f} s", end="\r")
            time.sleep(0.5)
        print(" " * 40, end="\r")
        log(f"Time for {name}!")
        dispense(ch, n)
    log("All doses for today are done.")

def parse(cmd):
    if cmd.isdigit() and int(cmd) in SERVOS:
        return int(cmd), 1
    if "x" in cmd:
        a, b = cmd.split("x", 1)
        if a.isdigit() and b.isdigit() and int(a) in SERVOS and 1 <= int(b) <= 30:
            return int(a), int(b)
    return None

try:
    log("Dr. Simi starting. Gates: " + ", ".join(f"{c}={GATE_NAMES.get(c, c)}" for c in SERVOS))
    all_to_load()
    print(__doc__.split("Menu:")[1])
    while True:
        cmd = input("Dr. Simi > ").strip().lower()
        if cmd == "q":
            break
        elif cmd == "s":
            schedule_demo()
        elif cmd == "z":
            all_to_load()
        elif (p := parse(cmd)):
            dispense(*p)
        else:
            print("0/1/2 = one pill, 1x3 = three pills from gate 1, s = schedule, z = zero, q = quit")
except KeyboardInterrupt:
    print()
finally:
    for ch in SERVOS:
        release(ch)
    log("Bye.")