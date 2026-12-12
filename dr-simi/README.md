# Dr. Simi: A Smart Pill Dispenser

**Interactive Devices, Fall 2026 · Cornell Tech · Final Project**

**Team:** Jacey Hu (fabrication: 3D printing, laser cutting, mechanism) · Gabriela (software: screen, mic) · Edmond Kong (hardware assembly, laser cutting)

![Classmates trying Dr. Simi at the final demo session](media/demo_session.jpg)

Dr. Simi is a tabletop pill dispenser. A caregiver loads up to three kinds of pills and sets a schedule. At dose time Dr. Simi reminds the user, releases exactly one pill per dose from the right compartment into a tray at the front, and asks the user to look at the camera to confirm the dose.

| | |
|---|---|
| **Pills** | 3 compartments, one servo-driven gate each |
| **Dose** | One pill per gate cycle, guaranteed by the mechanism |
| **Interface** | 5" touchscreen, camera check, speaker, 2 buttons |
| **Brain** | Raspberry Pi 5 + PCA9685 servo driver |
| **Body** | Laser-cut cardboard box, PLA printed gates, funnel and tray |

▶ **Videos:** [screen UI](media/demo_screen_ui.mp4) · [user testing](media/demo_user_testing.mp4) · [taking a pill](media/demo_take_pill.mp4) · [touchscreen](media/demo_touchscreen.mp4) · [first gate test](media/first_gate_test.mp4) (all in [§5](#5-video))

---

## Contents

1. [Project plan](#1-project-plan)
2. [Functioning project](#2-functioning-project)
3. [Design process](#3-design-process)
4. [Archive: how to rebuild Dr. Simi](#4-archive-how-to-rebuild-dr-simi)
5. [Video](#5-video)

---

## 1. Project plan

### Big idea
Missed or doubled doses are common, especially for older adults and people managing several medications. Existing pill organizers rely on the user remembering both the time and the right compartment. Dr. Simi takes both decisions away: the schedule lives in the device, and the mechanism can only release one pill at a time.

### Timeline

| Date | Milestone |
|---|---|
| Nov 9 | Concept submitted (two-person interaction device, later refined into a pill dispenser) |
| Nov 25 | Parametric CAD for all printed parts (`dr_simi_parts.scad`) and first laser-cut box files |
| Nov 27 to 29 | First test gate printed; found the servo-fit problems; reprinted bottom plate v3 and disc v2 |
| Nov 30 | First gate turning under code; funnel, tray and spacers printed |
| Dec 1 | Final gate plates (servo mount v6), funnel reprint, laser box v2 |
| Dec 1 to 6 | Two more gates assembled, cardboard box cut, screen mounted, three-gate demo code |
| Dec 7 | Prototype shown to the professor and tested by classmates at the demo session; block test pills printed |
| Dec 7 to 12 | Jam fixes (looser assembly, shake code), servo calibration, documentation |

Dates come from our photo and video timestamps and file dates.

### Parts

| Part | Qty | Notes |
|---|---|---|
| Raspberry Pi 5 | 1 | Hostname `jacey-pi` |
| PCA9685 16-channel servo driver (HAT/bonnet) | 1 | I2C address `0x40` |
| Miuzei MS18 micro servo (SG90-type, 9 g) | 3 | One per gate |
| Hosyond 5" IPS MIPI DSI touchscreen, 800×480 | 1 | Pi 5 needs the 22-pin to 15-pin FFC cable |
| Camera | 1 | Dose check ("look at the camera") |
| Speaker | 1 | Behind the front grille |
| Push buttons | 2 | Front panel, right side |
| APDS-9960 sensor | 1 | Planned as a pill-drop sensor, **not used** in the final build |
| PLA filament | ~400 g | Bambu Lab X1 Carbon / X2D at the MakerLAB |
| 2 to 3 mm cardboard (prototype box) | 3 sheets 24×18 in | Final version planned in 3 mm plywood or acrylic |
| 3 mm clear acrylic | 190×130 mm | Pill viewing window |
| M3×30 screws + nuts | 16 | 4 per gate, 2 for the funnel |
| Test pills | ~30 | Tic Tac mints (block pills tried too, see §3.8) |

### Fall-back plan
- **One gate instead of three.** Every gate is identical, so the demo works with a single gate (`demo_one_gate.py`).
- **Manual loading.** If pills tip over when poured, load the tube by hand, tilted at 45°, so they slide in flat.
- **Glue instead of printed clips.** If printers are booked, the screen is held with tape or hot glue on its black border.
- **Cardboard box.** The box is parametric; cardboard first, then plywood or acrylic once dimensions are confirmed.

---

## 2. Functioning project

| Front | Gates seen through the window |
|---|---|
| ![Front of Dr. Simi: three gates and tubes at the top, screen in the middle, tray at the bottom](media/front.jpg) | ![The three yellow gates on the gate shelf, funnel and tray below](media/gates_in_box.jpg) |

Front panel, top to bottom: the three gates and pill tubes behind the clear window, the touchscreen, and the blue pill tray. The camera sits in the round hole at the top right, the speaker is behind the dot grille, and the two buttons are on the right.

### How it works

```
   tube (one kind of pill)
        │
   ┌────▼────┐   LOAD: pocket under the tube, one pill falls in
   │  disc   │   servo turns 90°
   └────┬────┘   DROP: pocket over the exit hole, pill falls out
        │
   funnel (shared by all 3 gates)
        │
   tray at the front of the box
```

1. Each of the three **gates** holds one kind of pill in a vertical **tube**.
2. Inside each gate, a servo turns a **disc** that has a single pill-sized pocket.
3. At the **LOAD** angle, the pocket sits under the tube and exactly one pill drops in.
4. At the **DROP** angle, the pocket sits over the exit hole and the pill falls out. The tube and the exit are 90° apart, so there is never a straight path for a second pill.
5. All three gates drop into a shared **funnel** that leads to the **tray** at the front of the box.
6. The **schedule** (which gate, how many pills, when) runs on the Pi. The touchscreen shows the next dose.

### Interaction
- **Refill:** pull a tube out through the top panel, fill it, and slide it back in.
- **Dose time:** Dr. Simi dispenses, the screen and speaker remind the user, and the user takes the pill from the tray.
- **Demo mode:** a command menu lets anyone dispense on demand: `0`, `1`, `2` for one pill from a gate, `1x3` for three pills, `s` for the timed schedule demo.

### Screen
At dose time the screen greets the user by name, shows which pill to take and how many (for example "Omega-3 × 1"), and asks them to look at the camera so Dr. Simi can check that the dose was taken. A "Snooze 5 min" button pushes the reminder back.

![Dose screen: "Hi Jacey", Omega-3 × 1, "Checking... look at the camera", Snooze 5 min](media/demo_screen_ui_thumb.jpg)

> TODO (Gabriela): add the rest of the app flow (setup / schedule screens)

---

## 3. Design process

| CAD: printed parts | CAD: box cutaway |
|---|---|
| ![All printed parts from dr_simi_parts.scad](fabrication/preview/printed_parts.png) | ![Cutaway of the box with gates, funnel and tray](fabrication/preview/box_cutaway.png) |

![Three gates assembled in the CAD model](fabrication/preview/gates_assembled.png)

### 3.1 Mechanism concept
We chose a rotary-disc gate over a spring or auger because it guarantees one pill per cycle with a single cheap servo and no sensors. Each gate is a stack of three 50×50 mm plates plus the disc:

| Layer | Part | Role |
|---|---|---|
| Top | **A** top plate | Holds the tube; slot above the pocket at LOAD |
| | **Disc** | One pocket, driven by the servo horn |
| | **B** bottom plate | Posts set the gap for the disc; exit hole at DROP |
| Bottom | **C** servo mount | Holds the servo; legs set the shaft height |

### 3.2 Printing problems and fixes
| Problem | Cause | Fix |
|---|---|---|
| Slicer warning: servo mount "floating cantilever" | A `rotate([180,0,0])` in the source flipped it legs-down | Removed the rotation; mount prints plate-down, legs-up |
| Funnel came loose from the bed mid-print | Thin rim, tall part, small contact area | Inner and outer 8 mm brim plus tree supports |
| Horn would not fit in the disc | Horn recess printed facing down, so its ceiling was a messy bridge and the first layer squeezed the opening | Disc v2: printed recess-up, +0.2 mm clearance per side |

| Disc v1: messy horn recess | Reprinted bottom plate v3 and disc v2 (black) |
|---|---|
| ![First disc with a rough, bridged horn recess](media/disc_horn_recess_v1.jpg) | ![Black bottom plate v3 with the long slot and disc v2, next to the yellow v1 parts](media/bottom_v3_disc_v2.jpg) |

### 3.3 Fitting the real servo
The design assumed SG90 numbers. The MS18 we bought fit the mount but not the stack:
- **The top of the servo is keyhole-shaped**, not round, so it hit the bottom plate's 9 mm hole. We tried 13 mm, then changed it to a 21.5 mm long slot that clears both bumps (bottom plate v3).
- **The servo was taller than assumed**, so the disc sat above plate B's posts and plate A could not be screwed down. We tested with a 1 mm spacer plus an M3 nut, measured the right leg height (11 mm), and reprinted the mount (servo mount v6).

| The servo lifts plate B off the mount legs | Side view |
|---|---|
| ![Servo mount and bottom plate held up: the servo body pushes the plates apart](media/servo_too_tall.jpg) | ![Same stack from the side](media/servo_too_tall_2.jpg) |

### 3.4 Electronics and control
- Our first script drove the servo from GPIO18, but nothing moved: the servo was plugged into a **PCA9685 servo driver**. `i2cdetect -y 1` showed `0x40`, and we switched to Adafruit ServoKit.
- The SSH session dropped twice while servos were moving, likely the Pi browning out. We move one servo at a time and release each one after use.

[![First gate turning under code](media/first_gate_test_thumb.jpg)](media/first_gate_test.mp4)

*First gate test, Nov 30: the disc turning from LOAD to DROP (click to play).*

### 3.5 Per-servo calibration
Three "identical" servos behaved differently:
- One **buzzed at 0°** because it was hitting its end stop. It used 5° as LOAD.
- A replacement servo **rotated the opposite way** and **turned about 1.6× further** per commanded degree (58 commanded ≈ 90 real).

So we moved all angles into one file, `dr_simi_config.py`, and wrote `calibrate.py`: jog a servo with `+`/`-`, press `l` and `d` to record LOAD and DROP, and it prints the config line. The reversed servo uses LOAD 90 and a lower DROP so it can turn the other way.

### 3.6 Laser-cut box
- 260 × 320 × 160 mm finger-jointed box generated by `make_panels.py`, with a divider, a gate shelf, and camera and speaker shelves.
- Cutting was slow until we used **hairline strokes** and removed the text labels, which the laser was raster-engraving.
- The screen window was changed from a flush cut of the whole glass to a window the size of the **active area** (109 × 65.8 mm, offset 2 mm up because the bottom bezel is wider), with the glass behind the panel and held by Z-shaped clips (8 mm step).
- Refill holes became 13.5 × 18.5 mm rectangles and the tube grew to 135 mm, so a tube can be **pulled out through the top** to refill.

![Fitting the gates and tubes into the cardboard box](media/assembly.jpg)

### 3.7 Pills jamming
Tic Tacs sometimes stood upright in the pocket or a second pill got caught, stalling the disc. We found:
- Pills mostly **stood up during loading**, falling 12 cm into an empty tube. Loading the tube tilted fixed most of it.
- The tube (13.5 × 8.5 mm) was too loose for a 12 × 7 mm mint, leaving room to tumble.

### 3.8 Trying a pill that cannot flip (did not work)
Our first idea was to change the pill instead of the gate. A 13.0 × 7.8 × 5.2 mm block with 0.4 mm chamfers needs 13.72 mm of room to stand up and 8.96 mm to roll onto its edge. The tube only has 13.5 and 8.5 mm, so in theory a block that goes in flat cannot turn over, like coins in a coin tube. We made 3D-printed (`plate_test_pills_36.3mf`) and laser-cut versions (5 mm acrylic, with a three-size kerf test sheet).

**Result:** the block pills did not solve the jam. They still got stuck, so we dropped them and went back to fixing the gate itself.

### 3.9 Final fix: looser gates and a shaking servo
What made the demo work was a mechanical change plus a software one:
- **Looser assembly.** We reassembled the gates so the stack is less tight, giving the disc and the pill more room to move instead of pinching the pill.
- **Shake code.** `demo_dr_simi.py` now wiggles the disc at LOAD so the pill settles into the pocket, rocks back and forth just before DROP, shakes at DROP so the pill falls out, and holds there long enough before returning. All of these are constants at the top of the file:

| Constant | Value | What it does |
|---|---|---|
| `LOAD_SHAKES` | 3 | Wiggles at LOAD |
| `APPROACH_SHAKES` | 3 | Rocks just before DROP |
| `DROP_SHAKES` | 3 | Wiggles at DROP |
| `SHAKE_DEG` | 8° | Size of each wiggle |
| `SHAKE_WAIT` | 0.12 s | Time per half-wiggle |
| `LOAD_HOLD` / `DROP_HOLD` | 0.6 s / 1.2 s | Pause so the pill can fall in / out |

### 3.10 What we would do next
- Round tablets with a round tube and pocket, which is the most common real pill shape.
- A pill-drop sensor (break-beam or the APDS-9960) to confirm each dose and retry on a jam.
- A separate 5 V supply for the servos.
- Plywood or acrylic box, and tubes as pharmacy-filled cartridges.

---

## 4. Archive: how to rebuild Dr. Simi

### Repository layout
```
dr-simi/
├── README.md
├── code/
│   ├── dr_simi_config.py     # per-servo LOAD/DROP angles, pill names, demo schedule
│   ├── demo_dr_simi.py       # three-gate demo (menu + timed schedule + shake code)
│   ├── demo_one_gate.py      # single-gate fallback demo
│   ├── calibrate.py          # find LOAD/DROP angles for one servo
│   ├── servo_check_hat.py    # zero / step-by-step test for one gate
│   ├── servo_test.py         # early GPIO version (not used with the servo driver)
│   └── servo_check.py        # early GPIO version (not used with the servo driver)
├── media/                    # photos and videos used in this README
└── fabrication/
    ├── dr_simi_parts.scad    # parametric source for all printed parts (first version, see note)
    ├── *.3mf                 # Bambu Studio plates (see table below)
    ├── stl/                  # first-version STLs exported from the SCAD
    ├── preview/              # CAD renders and laser sheet previews
    ├── laser/                # SVGs for every panel and full sheets A to D
    └── laser_src/make_panels.py
```

### Printed parts (PLA, 0.20 mm layers, 3 walls, 20% infill)
| File | Contents | Notes |
|---|---|---|
| `plate_gates_x2_tubes_x2_v6.3mf` | 2 gates (A, B v3, C v6, disc v2) + 2 tubes + 2 funnel standoffs | **Final gate design.** Outer brim, no supports |
| `plate_bottom_v3_disc_v2.3mf` | Bottom plate v3 (21.5 mm slot) + disc v2 | Use to upgrade an older gate |
| `plate1_test_gate_with_tube.3mf` | First test gate | Superseded by v6 parts |
| `plate_funnel_only.3mf` | Funnel | Inner and outer 8 mm brim, tree supports, threshold 60° |
| `plate_funnel_tray_corners_spacers.3mf` | Tray, chute, corner blocks, spacers | |
| `plate_test_pills_36.3mf` | Block pills (§3.8, not used in the end) | 100% infill, no brim |

`dr_simi_parts.scad` and `stl/` are the **first version** of the parts (SG90 numbers, Tic Tac tube). The fixes from §3.2 and §3.3 (servo mount v6 with 11 mm legs, bottom plate v3 with the 21.5 mm slot, disc v2 printed recess-up) are in the `.3mf` plates above, so print gates from `plate_gates_x2_tubes_x2_v6.3mf`. The 135 mm pull-out tube and the 8 mm screen clips can be exported from the SCAD (`part = "tube"` / `part = "screen_clip"`) after setting the tube length and clip step.

### Laser-cut parts
`laser/sheet_A` to `sheet_D` (610 × 457 mm, Trotec Speedy 400). Measure the real sheet thickness first. If it is not 3.0 mm, set `T` in `make_panels.py` and regenerate. Red hairline = cut.

### Wiring
- Servo driver (PCA9685) on the Pi header, I2C address `0x40`.
- Servos on driver channels **0, 1, 2** (gate 1, 2, 3). Brown/black wire to GND.
- Screen: 22-to-15-pin FFC into **CAM/DISP 1**; add `dtoverlay=vc4-kms-dsi-7inch` to `/boot/firmware/config.txt`.

### Software setup on the Pi
```bash
sudo raspi-config        # Interface Options > I2C > Enable, then reboot
i2cdetect -y 1           # should show 40
pip3 install adafruit-circuitpython-servokit --break-system-packages
python3 -m pip install --user --break-system-packages 'gpiod>=2.2.2,<3'
```

### Assembly order (one gate)
1. Screw the servo into **C** (legs up, shaft at center, body to the right).
2. Set **B** on C's legs: posts up, exit to the front, long slot to the right.
3. `python3 servo_check_hat.py <ch> zero`, then press the horn onto the shaft (hub down) and the disc onto the horn (recess down, pocket on the left, under the tube). Screw it in with the smallest servo screw.
4. Set **A** on B's posts (socket up, opening on the left), then four M3×30 through all layers. **Do not overtighten:** the disc must turn freely and the pill needs room to move (§3.9).
5. Insert the tube (viewing slit to the front).
6. `python3 calibrate.py <ch>`: record LOAD and DROP and paste the printed line into `dr_simi_config.py`.
7. Hang the funnel under the gate shelf on the two 19 mm standoffs; put the tray under its spout.

### Running
```bash
cd ~/dr-simi/code
python3 demo_dr_simi.py
```
`0`/`1`/`2` dispense one pill, `1x3` dispenses three from gate 1, `s` runs the schedule, `z` returns all gates to LOAD, `q` quits. Pill names and the schedule live in `dr_simi_config.py`. If pills still stick, raise `DROP_SHAKES` or `SHAKE_DEG` in `demo_dr_simi.py`.

---

## 5. Video

Click a picture to open the video (GitHub plays it in the browser).

### Final demo session, Dec 7

| Screen UI at dose time (51 s) | User testing (42 s) |
|---|---|
| [![Screen UI video](media/demo_screen_ui_thumb.jpg)](media/demo_screen_ui.mp4) | [![User testing video](media/demo_user_testing_thumb.jpg)](media/demo_user_testing.mp4) |
| Dose reminder, camera check and snooze | Classmates walking up and using Dr. Simi |

| Taking the pill from the tray (26 s) | Using the touchscreen (53 s) |
|---|---|
| [![A user picks up the dispensed pill](media/demo_take_pill_thumb.jpg)](media/demo_take_pill.mp4) | [![A user taps the touchscreen](media/demo_touchscreen_thumb.jpg)](media/demo_touchscreen.mp4) |
| A user takes the dispensed pill from the tray | A user follows the on-screen prompt |

### Mechanism testing

| First gate test, Nov 30 (7 s) |
|---|
| [![First gate turning under code](media/first_gate_test_thumb.jpg)](media/first_gate_test.mp4) |
| The first assembled gate turning between LOAD and DROP |
