"""
Dr. Simi — laser-cut box generator
Finger-jointed box 260 W x 320 H x 160 D (3 mm material) + divider + shelves.

Run:  python3 make_panels.py   -> writes SVGs into ../laser/
Edit the PARAMETERS block to change sizes; cutout positions are in mm.

Coordinates
  Box:   X = width (left->right), Y = depth (front=0 -> back), Z = height (bottom=0)
  Front panel cutouts are given from its TOP-LEFT corner (x right, y down).
Colors in the SVG
  red  (#FF0000) = cut
  blue (#0000FF) = label only (set to engrave lightly, or ignore)
"""
import os, math

# ---------------- PARAMETERS ----------------
T   = 3.0      # material thickness (measure your sheet!)
W   = 260.0    # outer width
H   = 320.0    # outer height
D   = 160.0    # outer depth (incl. removable back panel)
FW  = 20.0     # target finger width
DP  = D - T    # depth of sides/top/bottom (back panel screws on the back)

# divider between the pill column (left) and the camera/speaker column (right)
DIV_X = 190.0                 # left face of the divider (X)
SHELF_Z_LEFT  = 172.0         # top of the gate shelf (left column)
SHELF_Z_CAM   = 210.0         # top of the camera shelf (right column)
SHELF_Z_SPK   = 120.0         # top of the speaker shelf (right column)
SHELF_TAB_Y   = [40.0, 120.0] # shelf tab centers (Y from front outer face)
DIV_TAB_Y     = [30.0, 80.0, 130.0]  # divider tab centers into top/bottom
TAB_W = 20.0

# gate modules (must match the SCAD file): axis X positions, axis Y
GATE_X = [42.0, 100.0, 158.0]
GATE_Y = 55.0
R_POCKET = 13.0
CORNER = 21.0
FUNNEL_EAR_X = [17.0, 183.0]   # funnel hangs from the gate shelf on 2 ears
FUNNEL_EAR_Y = 61.0

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "laser")

# ---------------- edge patterns ----------------
def mid(L, start_out):
    n = max(3, round(L / FW))
    if n % 2 == 0: n += 1
    return [(L / n, (i % 2 == 0) == start_out) for i in range(n)]

def sym(L, owner):
    """edge between front/back-type (owner of the corners) and its mate"""
    if owner: return [(T, True)] + mid(L - 2*T, False) + [(T, True)]
    return [(T, False)] + mid(L - 2*T, True) + [(T, False)]

def side_top(L, is_side):
    """side<->top/bottom edge, written FRONT -> BACK"""
    return [(T, False)] + mid(L - T, is_side)

def straight(L): return [(L, True)]

def rev(e): return list(reversed(e))

def tabs(L, centers, tab_w=TAB_W, offset=0.0):
    """edge that is recessed (in) except tabs (out) at given centers"""
    cuts = sorted(centers)
    segs, pos = [], 0.0
    for c in cuts:
        a, b = c - offset - tab_w/2, c - offset + tab_w/2
        segs.append((a - pos, False)); segs.append((b - a, True)); pos = b
    segs.append((L - pos, False))
    return segs

def panel(w, h, edges):
    """edges = [bottom, right, top, left] in CCW order; returns polygon pts"""
    corners = [(0,0),(w,0),(w,h),(0,h)]
    dirs    = [(1,0),(0,1),(-1,0),(0,-1)]
    norms   = [(0,1),(-1,0),(0,-1),(1,0)]
    pts = []
    for k in range(4):
        P, d, n = corners[k], dirs[k], norms[k]
        e = edges[k]
        L = w if k % 2 == 0 else h
        assert abs(sum(s for s,_ in e) - L) < 1e-6, (k, sum(s for s,_ in e), L)
        pe = edges[k-1]; pn = norms[k-1]
        o_prev = 0 if pe[-1][1] else T
        o0 = 0 if e[0][1] else T
        pts.append((P[0] + o0*n[0] + o_prev*pn[0], P[1] + o0*n[1] + o_prev*pn[1]))
        a = 0.0
        for i in range(len(e) - 1):
            a += e[i][0]
            oi  = 0 if e[i][1] else T
            oj  = 0 if e[i+1][1] else T
            if oi != oj:
                pts.append((P[0] + a*d[0] + oi*n[0], P[1] + a*d[1] + oi*n[1]))
                pts.append((P[0] + a*d[0] + oj*n[0], P[1] + a*d[1] + oj*n[1]))
    return pts

# ---------------- SVG helpers ----------------
class Part:
    def __init__(self, name, w, h, outline, label=""):
        self.name, self.w, self.h, self.outline, self.label = name, w, h, outline, label
        self.rects, self.circles = [], []
    def rect(self, x0, y0, x1, y1): self.rects.append((min(x0,x1), min(y0,y1), abs(x1-x0), abs(y1-y0))); return self
    def circle(self, cx, cy, d): self.circles.append((cx, cy, d/2)); return self
    def svg_body(self, ox=0, oy=0):
        # convert y-up panel coords to SVG y-down
        fy = lambda y: oy + (self.h - y)
        s = []
        p = " ".join(f"{ox+x:.3f},{fy(y):.3f}" for x, y in self.outline)
        s.append(f'<polygon points="{p}" fill="none" stroke="#FF0000" stroke-width="0.1"/>')
        for x, y, w, h in self.rects:
            s.append(f'<rect x="{ox+x:.3f}" y="{fy(y+h):.3f}" width="{w:.3f}" height="{h:.3f}" fill="none" stroke="#FF0000" stroke-width="0.1"/>')
        for cx, cy, r in self.circles:
            s.append(f'<circle cx="{ox+cx:.3f}" cy="{fy(cy):.3f}" r="{r:.3f}" fill="none" stroke="#FF0000" stroke-width="0.1"/>')
        if self.label:
            s.append(f'<text x="{ox+self.w/2:.1f}" y="{oy+self.h/2:.1f}" font-size="6" font-family="sans-serif" text-anchor="middle" fill="#0000FF">{self.label}</text>')
        return "\n".join(s)

def write_svg(path, parts_with_pos, sw, sh):
    body = "\n".join(p.svg_body(x, y) for p, x, y in parts_with_pos)
    with open(path, "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{sw}mm" height="{sh}mm" viewBox="0 0 {sw} {sh}">\n{body}\n</svg>\n')

# ---------------- PANELS ----------------
parts = {}

# FRONT (viewed from outside). Cutouts from TOP-LEFT (x, y_down) -> y_up = H - y
front = Part("front", W, H, panel(W, H, [sym(W,True), sym(H,True), sym(W,True), sym(H,True)]), "FRONT (outside face)")
fy = lambda y: H - y
front.rect(20-5, fy(17+3), 20+5, fy(17-3))              # APDS-9960 window 10x6
front.rect(10, fy(143), 186, fy(30))                    # pill window 176x113
# screen: Hosyond 5" DSI. Window = active area (108 x 64.8) + 0.5 mm each side.
# The glass sits BEHIND the panel (held by printed clips). Black border: top 3, bottom 7, left/right 5.5,
# so the active area center is 2 mm above the glass center. Mount the screen with the WIDE border at the bottom.
sx, sy, sw_, sh_ = 100, 207.2, 109.0, 65.8
front.rect(sx-sw_/2, fy(sy+sh_/2), sx+sw_/2, fy(sy-sh_/2))
front.rect(60, fy(308), 140, fy(268))                   # tray opening 80x40
front.circle(225, fy(40), 20)                           # camera lens hole
for i in range(4):
    for j in range(6):
        front.circle(214.5 + 7*i, fy(142.5 + 7*j), 3)   # speaker grille
front.circle(225, fy(225), 15)                          # green button
front.circle(225, fy(262), 15)                          # red button
parts["front"] = front

# BACK (removable, screws into 4 printed corner blocks)
back = Part("back", W, H, [(0,0),(W,0),(W,H),(0,H)], "BACK (removable)")
for x, y in [(10.5,10.5),(W-10.5,10.5),(10.5,H-10.5),(W-10.5,H-10.5)]:
    back.circle(x, y, 3.4)
back.circle(W/2, 22, 25)                                # power / cable hole
parts["back"] = back

# SIDES (x = Y depth from front, y = Z). Left side gets the gate-shelf slots,
# right side gets the camera + speaker shelf slots.
def side(name, slot_zs, label):
    p = Part(name, DP, H, panel(DP, H, [side_top(DP, True), straight(H), rev(side_top(DP, True)), sym(H, False)]), label)
    for z in slot_zs:
        for yc in SHELF_TAB_Y:
            p.rect(yc - TAB_W/2, z - T, yc + TAB_W/2, z)
    return p
parts["side_left"]  = side("side_left",  [SHELF_Z_LEFT], "LEFT SIDE (front edge = fingers)")
parts["side_right"] = side("side_right", [SHELF_Z_CAM, SHELF_Z_SPK], "RIGHT SIDE (front edge = fingers)")

# TOP / BOTTOM (x = X, y = Y from front)
def topbottom(name, label):
    return Part(name, W, DP, panel(W, DP, [sym(W, False), side_top(DP, False), straight(W), rev(side_top(DP, False))]), label)
top = topbottom("top", "TOP (front edge at bottom)")
for gx in GATE_X:
    top.circle(gx - R_POCKET, GATE_Y, 16)                # refill holes above the tubes
for yc in DIV_TAB_Y:
    top.rect(DIV_X, yc - TAB_W/2, DIV_X + T, yc + TAB_W/2)
parts["top"] = top

bottom = topbottom("bottom", "BOTTOM (front edge at bottom)")
for yc in DIV_TAB_Y:
    bottom.rect(DIV_X, yc - TAB_W/2, DIV_X + T, yc + TAB_W/2)
for px in [15.0, 105.0]:                                 # 2 Raspberry Pi footprints (58x49 holes, M2.5)
    for hx, hy in [(3.5,3.5),(61.5,3.5),(3.5,52.5),(61.5,52.5)]:
        bottom.circle(px + hx, 95.0 + hy, 2.7)
parts["bottom"] = bottom

# DIVIDER (x = Y - T, y = Z; tabs into top & bottom)
DIV_D = DP - T   # 154: from front-panel inner face to back-panel inner face
div_edges = [tabs(DIV_D, DIV_TAB_Y, offset=T), straight(H), rev(tabs(DIV_D, DIV_TAB_Y, offset=T)), straight(H)]
divider = Part("divider", DIV_D, H, panel(DIV_D, H, div_edges), "DIVIDER")
for z in [SHELF_Z_LEFT, SHELF_Z_CAM, SHELF_Z_SPK]:
    for yc in SHELF_TAB_Y:
        divider.rect(yc - T - TAB_W/2, z - T, yc - T + TAB_W/2, z)
divider.circle(77, 80, 20)    # cable pass-through (buttons -> UI Pi)
divider.circle(77, 225, 20)   # cable pass-through (camera USB)
parts["divider"] = divider

# SHELVES (x = X, y = Y - T)
def shelf(name, x0, x1, label):
    w = x1 - x0
    e_side = tabs(DIV_D, SHELF_TAB_Y, offset=T)
    return Part(name, w, DIV_D, panel(w, DIV_D, [straight(w), e_side, straight(w), rev(e_side)]), label), x0
gate_shelf, gx0 = shelf("shelf_gates", 0.0, DIV_X + T, "GATE SHELF (front edge at bottom)")
for gx in GATE_X:
    cx, cy = gx - gx0, GATE_Y - T
    gate_shelf.rect(cx - 9, cy - 20, cx + 18, cy + 7)              # servo body + pill drop
    for dx in (-CORNER, CORNER):
        for dy in (-CORNER, CORNER):
            gate_shelf.circle(cx + dx, cy + dy, 3.4)               # M3 through the gate stack
for ex in FUNNEL_EAR_X:
    gate_shelf.circle(ex - gx0, FUNNEL_EAR_Y - T, 3.4)             # funnel hangers
parts["shelf_gates"] = gate_shelf
cam_shelf, _ = shelf("shelf_camera", DIV_X, W, "CAMERA SHELF")
spk_shelf, _ = shelf("shelf_speaker", DIV_X, W, "SPEAKER SHELF")
parts["shelf_camera"], parts["shelf_speaker"] = cam_shelf, spk_shelf

# CLEAR WINDOW INSERT (clear acrylic, glued behind the pill window)
win = Part("window_insert", 184, 121, [(0,0),(184,0),(184,121),(0,121)], "CLEAR WINDOW (acrylic)")
parts["window_insert"] = win

# ---------------- write files ----------------
os.makedirs(OUT, exist_ok=True)
for name, p in parts.items():
    write_svg(os.path.join(OUT, f"{name}.svg"), [(p, 5, 5)], p.w + 10, p.h + 10)

# sheet layouts for a 610 x 457 mm (24 x 18 in) laser bed
G = 6
sheets = {
  "sheet_A_front_back":  [("front", G, G), ("back", W + 2*G, G)],
  "sheet_B_sides_top":   [("side_left", G, G), ("side_right", DP + 2*G, G), ("top", None, None)],
  "sheet_C_bottom_inner":[("bottom", None, None), ("divider", None, None), ("shelf_gates", None, None),
                          ("shelf_camera", None, None), ("shelf_speaker", None, None)],
  "sheet_D_clear_acrylic":[("window_insert", G, G)],
}
# rotated placement helper: rotate panels that are wider than tall into portrait
def rotated(p):
    q = Part(p.name + "_r", p.h, p.w, [(p.h - y, x) for x, y in p.outline], p.label.replace("front edge at bottom", "front edge on the RIGHT").replace("CAMERA SHELF","CAMERA SHELF (front edge right)").replace("SPEAKER SHELF","SPEAKER SHELF (front edge right)"))
    q.rects = [(p.h - (y + h), x, h, w) for x, y, w, h in p.rects]
    q.circles = [(p.h - cy, cx, r) for cx, cy, r in p.circles]
    return q
SW, SH = 610, 457
# sheet B: two sides + top rotated
B = [(parts["side_left"], G, G), (parts["side_right"], DP + 2*G, G), (rotated(parts["top"]), 2*DP + 3*G, G)]
# sheet C: bottom rotated, divider, gate shelf, camera + speaker shelves rotated under the gate shelf
bx = G; C = [(rotated(parts["bottom"]), bx, G)]
bx += DP + G; C.append((parts["divider"], bx, G))
bx += DIV_D + G; C.append((parts["shelf_gates"], bx, G))
C.append((rotated(parts["shelf_camera"]), bx, DIV_D + 2*G))
C.append((rotated(parts["shelf_speaker"]), bx, DIV_D + 2*G + (W - DIV_X) + G))
layouts = {
  "sheet_A_front_back": [(parts["front"], G, G), (parts["back"], W + 2*G, G)],
  "sheet_B_sides_top": B,
  "sheet_C_bottom_inner": C,
  "sheet_D_clear_acrylic": [(parts["window_insert"], G, G)],
}
for name, lst in layouts.items():
    for p, x, y in lst:
        assert x + p.w <= SW and y + p.h <= SH, (name, p.name, x + p.w, y + p.h)
    write_svg(os.path.join(OUT, f"{name}.svg"), lst, SW, SH)
print("wrote", len(parts), "panels and", len(layouts), "sheets to", os.path.normpath(OUT))
