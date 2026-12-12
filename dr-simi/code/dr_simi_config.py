# Dr. Simi shared settings. Edit here; every script reads this file.
#
# SERVOS: driver-board channel -> (LOAD angle, DROP angle)
#   LOAD = pocket under the tube (left), DROP = pocket over the exit (front).
#   If a servo buzzes while holding LOAD, it is hitting its end stop:
#   use 5 / 95 for that one, and re-seat its horn while it sits at 5 deg.
SERVOS = {
    0: (0, 90),    # gate 1
    1: (5, 95),    # gate 2  <- the one that buzzed at 0 deg (change if it was a different channel)
    2: (0, 90),    # gate 3
}

PULSE_MIN_US, PULSE_MAX_US = 500, 2400   # SG90 / Miuzei MS18

# Demo prescription: which gate (channel) holds which pill.
GATE_NAMES = {0: "Vitamin C", 1: "Vitamin D", 2: "Iron"}

# Schedule demo: (seconds after start, channel, pills)
SCHEDULE = [
    (5,  0, 1),
    (15, 1, 2),
    (25, 2, 1),
    (35, 0, 1),
]
