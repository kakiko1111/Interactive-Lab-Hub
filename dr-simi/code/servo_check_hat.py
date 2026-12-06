#!/usr/bin/env python3
"""
Dr. Simi: zero + rotation check using a PCA9685 servo board
(SparkFun Servo pHAT, Adafruit Servo HAT/Bonnet, or any 16-channel PCA9685 board, I2C address 0x40)

Setup once:
  sudo raspi-config  -> Interface Options -> I2C -> Enable   (then reboot)
  i2cdetect -y 1                                             # you should see 40
  pip3 install adafruit-circuitpython-servokit --break-system-packages
    (or inside your venv: pip install adafruit-circuitpython-servokit)

Run:
  python3 servo_check_hat.py 0         # servo on channel 0, full check, 5 fast cycles
  python3 servo_check_hat.py 0 20      # channel 0, 20 fast cycles
  python3 servo_check_hat.py 0 zero    # channel 0, just move to 0 deg and hold (for attaching the horn)
"""
import sys
from time import sleep
from adafruit_servokit import ServoKit

CH = int(sys.argv[1]) if len(sys.argv) > 1 else 0
ARG = sys.argv[2] if len(sys.argv) > 2 else "5"
LOAD, DROP = 0, 90          # if the disc turns the wrong way, swap: LOAD, DROP = 90, 0
STEP_DEG, STEP_WAIT = 5, 0.15

kit = ServoKit(channels=16)
servo = kit.servo[CH]
servo.set_pulse_width_range(500, 2400)   # SG90 / MS18
servo.actuation_range = 180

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
    if ARG == "zero":
        go(LOAD, 1.0)
        print(f"Channel {CH} at {LOAD} deg. Attach the horn now. Ctrl+C when finished.")
        while True:
            sleep(1)

    cycles = int(ARG)
    print(f"Using channel {CH}")
    print("STEP 0: wiggle test (0 -> 45 -> 0). The servo should move.")
    go(0, 0.8); go(45, 0.8); go(0, 0.8)
    if not ask("Did the servo move?"):
        print("Check: servo plugged into the right channel, brown/black wire on GND (outer edge),")
        print("and the board has servo power (some boards need a separate 5V supply or a USB-C cable on the board).")
        sys.exit(0)

    print("STEP 1: moving to LOAD position (0 deg)")
    go(LOAD, 1.0)
    if not ask("Is the disc pocket right under the tube opening (left side)?"):
        print("Take the disc off, re-seat the horn one tooth over, and run again.")
        sys.exit(0)

    print("STEP 2: slow sweep. Watch the disc and listen for rubbing.")
    slow(LOAD, DROP)
    if not ask("At 90 deg, is the pocket over the exit (front)? Did it turn smoothly?"):
        print("Wrong direction: swap LOAD/DROP at the top of this file.")
        print("Rubbing or sticking: loosen the 4 corner screws a little, or adjust the spacers.")
        go(LOAD); sys.exit(0)
    slow(DROP, LOAD)

    print(f"STEP 3: {cycles} normal-speed cycles. Put pills in the tube now if you want.")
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
    servo.angle = None   # release the servo so it doesn't buzz
