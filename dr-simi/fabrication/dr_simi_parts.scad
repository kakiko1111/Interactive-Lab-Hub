// =====================================================================
//  Dr. Simi — intelligent pill dispenser · 3D-printed parts
//  IDD final project (Jacey Hu, Gabriela Yaulli, Edmond Kong)
//
//  One parametric file for every printed part.
//  1. MEASURE your Tic Tacs and SG90 servo, update the PARAMETERS below.
//  2. Pick a part with `part = "..."` (or the OpenSCAD Customizer).
//  3. Render (F6) and export STL.
//
//  Units: mm. Module axis = servo shaft = center of the 50×50 plates.
//  Local orientation:  -Y = front of the box,  +X = right.
//    tube / pocket load position : (-13, 0)  (left of the axis)
//    exit slot                    : rotated exit_angle from the tube,
//                                   toward the front (0, -13) at 90°
//    servo body runs toward +X under the plates
// =====================================================================

/* [Which part] */
part = "assembly"; // [assembly, top_plate, disc, bottom_plate, servo_mount, tube, funnel, chute, tray, corner_block, screen_clip, test_gate]

/* [Pill (Tic Tac) — MEASURE] */
pill_L = 12;    // length
pill_W = 7;     // width
pill_T = 5;     // thickness

/* [Gate geometry] */
slot_extra   = 1.5;  // slot = pill + this (wiggle room)
plate        = 50;   // plate size (square)
plate_t      = 3;    // plate thickness
disc_d       = 40;   // disc diameter
disc_extra_t = 0.5;  // disc thickness = pill_T + this  (ONE pill fits)
disc_gap     = 0.5;  // extra gap between plates (disc clearance)
r_pocket     = 13;   // pocket radius from the servo axis
exit_angle   = 90;   // exit slot angle from the tube slot (use 75–80 for MG90D servos)
chamfer      = 0.8;  // chamfer on the underside of the top-plate slot
fit          = 0.3;  // press-fit / clearance tolerance

/* [Tube] */
tube_wall    = 1.6;
tube_len     = 118;  // top ends ~4 mm under the top panel (refill hole)
window_w     = 3;    // viewing slit on the front face (0 = none)
collar_h     = 6;    // socket on the top plate that holds the tube

/* [Hardware] */
m3_hole      = 3.4;  // M3 clearance
m3_tap       = 2.8;  // hole for an M3 screw to self-tap into plastic
corner       = 21;   // corner hole offset from the axis
post_d       = 8;    // corner post diameter

/* [SG90 servo — MEASURE] */
servo_L          = 22.5; // body length (without tabs)
servo_W          = 12.2; // body width
shaft_from_end   = 5.9;  // shaft center to the nearest body end
tab_hole_in      = 2.4;  // tab screw hole beyond the body end
servo_screw      = 2.0;  // self-tap hole for the servo's own screws
shaft_above_tab  = 10.5; // top of the mounting tabs -> tip of the output shaft
horn_len         = 33;   // double-arm horn length
horn_w           = 6.5;  // horn arm width (widest point)
horn_t           = 1.8;  // horn arm thickness (recess depth in the disc)
hub_clear_d      = 9;    // hole in the bottom plate for the horn hub
screw_access_d   = 6;    // hole in the top plate / disc for the horn screwdriver

/* [Funnel / chute / tray] */
funnel_top_x  = 150;
funnel_top_y  = 50;
funnel_out    = 22;    // square outlet (inside)
funnel_h      = 76;
funnel_wall   = 2;
spout_len     = 15;
ear_out       = 8;     // ear hole beyond the rim -> holes 166 mm apart (box X 17 & 183)
chute_len     = 55;
chute_inner_w = 28;
tray_x = 76; tray_y = 60; tray_h = 30;

/* [Screen clip] */
screen_t   = 5;   // screen module thickness (MEASURE)
panel_t    = 3;   // laser-cut panel thickness

// ---------------- derived ----------------
slot_L  = pill_L + slot_extra;      // tangential (long) dimension
slot_W  = pill_W + slot_extra;      // radial (short) dimension
disc_t  = pill_T + disc_extra_t;
gap     = disc_t + disc_gap;        // space between plates (= post height)
tube_ox = slot_W + 2*tube_wall;     // tube outer, X (radial)
tube_oy = slot_L + 2*tube_wall;     // tube outer, Y (tangential)
leg_h   = shaft_above_tab - plate_t; // servo-mount leg height
$fn = 64;

// slot centered at polar (r, ang), long side tangential
module slot2d(r, ang, L=slot_L, W=slot_W) {
    rotate(ang) translate([r, 0]) square([W, L], center=true);
}
tube_ang = 180;                 // tube slot at (-r, 0)
exit_ang = tube_ang + exit_angle; // 270 = (0, -r) = front at 90°

module corner_pts() { for (x=[-1,1], y=[-1,1]) translate([x*corner, y*corner]) children(); }

// ===================== PARTS =====================

// Bottom plate: center hub hole, exit slot, 4 posts that set the disc gap
module bottom_plate() {
    difference() {
        union() {
            translate([-plate/2, -plate/2, 0]) cube([plate, plate, plate_t]);
            corner_pts() cylinder(d=post_d, h=plate_t+gap);
        }
        translate([0,0,-1]) cylinder(d=hub_clear_d, h=plate_t+2);
        translate([0,0,-1]) linear_extrude(plate_t+2) slot2d(r_pocket, exit_ang);
        corner_pts() translate([0,0,-1]) cylinder(d=m3_hole, h=plate_t+gap+2);
    }
}

// Top plate: tube slot (chamfered underneath), tube socket, screwdriver hole
module top_plate() {
    difference() {
        union() {
            translate([-plate/2, -plate/2, 0]) cube([plate, plate, plate_t]);
            // tube socket
            rotate(tube_ang) translate([r_pocket, 0, plate_t])
                linear_extrude(collar_h) difference() {
                    square([tube_ox+fit+2*tube_wall, tube_oy+fit+2*tube_wall], center=true);
                    square([tube_ox+fit, tube_oy+fit], center=true);
                }
        }
        // slot through the plate
        translate([0,0,-1]) linear_extrude(plate_t+2) slot2d(r_pocket, tube_ang);
        // chamfer on the underside: sweeps a 2nd pill back up instead of jamming
        hull() {
            translate([0,0,-0.01]) linear_extrude(0.01) slot2d(r_pocket, tube_ang, slot_L+2*chamfer, slot_W+2*chamfer);
            translate([0,0,chamfer]) linear_extrude(0.01) slot2d(r_pocket, tube_ang);
        }
        translate([0,0,-1]) cylinder(d=screw_access_d, h=plate_t+2);
        corner_pts() translate([0,0,-1]) cylinder(d=m3_hole, h=plate_t+2);
    }
}

// Disc: one pill pocket, horn recess underneath, screwdriver hole
module disc() {
    difference() {
        cylinder(d=disc_d, h=disc_t);
        // pill pocket (at load position when servo = 0°)
        translate([0,0,-1]) linear_extrude(disc_t+2) slot2d(r_pocket, tube_ang);
        // double-arm horn recess, arms along Y (clear of the pocket)
        translate([0,0,-0.01]) linear_extrude(horn_t+fit) hull() {
            translate([0,  (horn_len/2 - horn_w/2)]) circle(d=horn_w*0.8+fit);
            translate([0, -(horn_len/2 - horn_w/2)]) circle(d=horn_w*0.8+fit);
            circle(d=horn_w+2+fit);
        }
        translate([0,0,-1]) cylinder(d=5, h=disc_t+2); // horn screw head / screwdriver
    }
}

// Servo mount: hangs under the bottom plate on 4 legs, holds the SG90
// by its tabs. Print upside down (legs up) — no supports.
module servo_mount() {
    body_x0 = -shaft_from_end;            // body front end (toward -X)
    body_x1 = servo_L - shaft_from_end;   // body back end
    difference() {
        union() {
            translate([-plate/2, -plate/2, 0]) cube([plate, plate, plate_t]);
            corner_pts() translate([0,0,plate_t]) cylinder(d=post_d, h=leg_h);
        }
        // servo body pass-through
        translate([body_x0 - 0.5, -servo_W/2 - 0.4, -1])
            cube([servo_L + 1, servo_W + 0.8, plate_t + 2]);
        // servo tab screws
        for (x = [body_x0 - tab_hole_in, body_x1 + tab_hole_in])
            translate([x, 0, -1]) cylinder(d=servo_screw, h=plate_t+2);
        // pill drop-through under the exit slot
        rotate(exit_ang) translate([r_pocket, 0, -1])
            linear_extrude(plate_t+2) square([slot_W+5, slot_L+5], center=true);
        corner_pts() translate([0,0,-1]) cylinder(d=m3_hole, h=plate_t+leg_h+2);
    }
}

// Tube channel: forces Tic Tacs to stack flat, single file
module tube() {
    difference() {
        translate([-tube_ox/2, -tube_oy/2, 0]) cube([tube_ox, tube_oy, tube_len]);
        translate([-slot_W/2, -slot_L/2, -1]) cube([slot_W, slot_L, tube_len+2]);
        // viewing slit on the front face (-Y)
        if (window_w > 0)
            translate([-window_w/2, -tube_oy/2 - 1, 12]) cube([window_w, tube_wall + 2, tube_len - 24]);
    }
}

// Funnel: catches all 3 exits, outlet spout below
module funnel() {
    w = funnel_wall;
    difference() {
        union() {
            hull() {
                translate([-funnel_top_x/2, -funnel_top_y/2, funnel_h - 0.01]) cube([funnel_top_x, funnel_top_y, 0.01]);
                translate([-(funnel_out+2*w)/2, -(funnel_out+2*w)/2, 0]) cube([funnel_out+2*w, funnel_out+2*w, 0.01]);
            }
            // spout
            translate([-(funnel_out+2*w)/2, -(funnel_out+2*w)/2, -spout_len]) cube([funnel_out+2*w, funnel_out+2*w, spout_len]);
            // 2 hanging ears, centered on the short ends (match the gate-shelf holes)
            for (x=[-1,1]) translate([0, 0, funnel_h - 3]) hull() {
                translate([x*(funnel_top_x/2 + ear_out), 0, 0]) cylinder(d=12, h=3);
                translate([x*(funnel_top_x/2 - 1) - 1, -6, 0]) cube([2, 12, 3]);
            }
        }
        hull() {
            translate([-(funnel_top_x-2*w)/2, -(funnel_top_y-2*w)/2, funnel_h]) cube([funnel_top_x-2*w, funnel_top_y-2*w, 0.02]);
            translate([-funnel_out/2, -funnel_out/2, 0]) cube([funnel_out, funnel_out, 0.01]);
        }
        translate([-funnel_out/2, -funnel_out/2, -spout_len - 1]) cube([funnel_out, funnel_out, spout_len + 1.02]);
        for (x=[-1,1]) translate([x*(funnel_top_x/2 + ear_out), 0, funnel_h - 4]) cylinder(d=m3_hole, h=6);
    }
}

// Chute: U-channel from the funnel spout down to the tray (~40° slope)
module chute() {
    w = 2; side = 15;
    difference() {
        translate([-(chute_inner_w+2*w)/2, 0, 0]) cube([chute_inner_w+2*w, chute_len, side + w]);
        translate([-chute_inner_w/2, -1, w]) cube([chute_inner_w, chute_len+2, side + 1]);
    }
}

// Tray: low front lip so pills are easy to grab
module tray() {
    w = 2;
    difference() {
        translate([-tray_x/2, 0, 0]) cube([tray_x, tray_y, tray_h]);
        translate([-tray_x/2 + w, w, w]) cube([tray_x - 2*w, tray_y - 2*w, tray_h]);
        // lowered front + finger scoop
        translate([-tray_x/2 + w, -1, 14]) cube([tray_x - 2*w, w + 2, tray_h]);
        translate([0, -1, 14]) rotate([-90,0,0]) cylinder(d=30, h=w+2);
    }
}

// Corner block: glue into the 4 back corners, back panel screws into it
module corner_block() {
    difference() {
        cube([15, 15, 15]);
        translate([7.5, 7.5, -1]) cylinder(d=m3_tap, h=17);
    }
}

// Screen clip: glue to the back of the front panel, holds the screen edge
module screen_clip() {
    step = max(screen_t - panel_t, 0);
    union() {
        cube([20, 8, 3]);                       // glued to the panel back
        translate([0, 8, 0]) cube([20, 2, 3 + step]); // riser
        translate([0, 8, step]) cube([20, 6, 3]);     // lip over the screen edge
    }
}

// ================= ASSEMBLY (preview only) =================
module gate_assembly(angle=0) {
    color("SlateGray")   translate([0,0,-plate_t-leg_h]) servo_mount();
    color("Gainsboro")   bottom_plate();
    color("Tomato")      translate([0,0,plate_t + disc_gap/2]) rotate(angle) disc();
    color("Gainsboro")   translate([0,0,plate_t+gap]) top_plate();
    color("MediumAquamarine", 0.8) translate([0,0,2*plate_t+gap]) rotate(tube_ang) translate([r_pocket,0,0]) tube();
}

if (part == "assembly") {
    for (i = [0:2]) translate([i*58, 0, 0]) gate_assembly();
}
else if (part == "test_gate")    gate_assembly();
else if (part == "top_plate")    top_plate();
else if (part == "disc")         disc();
else if (part == "bottom_plate") bottom_plate();
else if (part == "servo_mount")  rotate([180,0,0]) servo_mount(); // legs up for printing
else if (part == "tube")         tube();
else if (part == "funnel")       rotate([180,0,0]) translate([0,0,-funnel_h]) funnel(); // wide rim on the bed
else if (part == "chute")        chute();
else if (part == "tray")         tray();
else if (part == "corner_block") corner_block();
else if (part == "screen_clip")  screen_clip();
