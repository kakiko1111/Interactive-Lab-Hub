#!/usr/bin/env python3
"""
Dr. Simi: find the real LOAD and DROP angles for one gate.

Run on the Pi:   python3 calibrate.py 1        (channel 1)

Type an angle (0-180) and press Enter; the servo moves there.
  +  / -      nudge by 2 degrees
  l           save the current angle as LOAD (pocket right under the tube opening)
  d           save the current angle as DROP (pocket right over the exit hole)
  q           quit and print the line to paste into dr_simi_config.py
"""
import sys
from adafruit_servokit import ServoKit
from dr_simi_config import SERVOS, PULSE_MIN_US, PULSE_MAX_US

ch = int(sys.argv[1]) if len(sys.argv) > 1 else 0
load, drop = SERVOS.get(ch, (0, 90))
kit = ServoKit(channels=16)
s = kit.servo[ch]
s.set_pulse_width_range(PULSE_MIN_US, PULSE_MAX_US)

angle = load
s.angle = angle
print(__doc__)
print(f"Channel {ch}. Current config: LOAD={load}, DROP={drop}. Now at {angle} deg.")
try:
    while True:
        cmd = input(f"[{angle:5.1f} deg] > ").strip().lower()
        if cmd == "q":
            break
        elif cmd == "+":
            angle = min(180, angle + 2)
        elif cmd == "-":
            angle = max(0, angle - 2)
        elif cmd == "l":
            load = angle; print(f"  LOAD = {load}"); continue
        elif cmd == "d":
            drop = angle; print(f"  DROP = {drop}"); continue
        else:
            try:
                angle = max(0.0, min(180.0, float(cmd)))
            except ValueError:
                print("  type an angle, + / -, l, d or q"); continue
        s.angle = angle
finally:
    s.angle = None
    print(f"\nPaste this line into SERVOS in dr_simi_config.py:\n    {ch}: ({load:g}, {drop:g}),")
