import math
import os
import sys
import cadquery as cq

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "salida_v15")
os.makedirs(OUT, exist_ok=True)
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
if not os.path.exists(FONT):
    FONT = None

B, A, R = 68.0, 152.0, 26.0
YB = 26.0
D = 47.0
T = 2.6
TF = 2.4
DOOR = 3.2
CLR = 0.3

LENS = (0.0, 140.0)
VIS_T = 1.0
TRACK = (25.0, 12.0)
TRACK_X = 5.5
CAM_BOARD = (27.0, 40.5, 1.6)
CAM_Z = 12.0
TFT_C = (0.0, 105.6)
TFT_BOARD = (35.7, 60.0)
TFT_GLASS = (34.6, 47.8, 2.0)
TFT_WIN = (0.0, 107.1, 31.2, 41.4)
TFT_BEZ = 6.6
NFC_C = (0.0, 44.0)
DIFF_HOLE = 52.4
DIFF_RECESS = 62.0
ARO = (64.0, 70.0)
PN532 = (42.7, 40.4)
PN532_Z = 5.7
LED_POS = [(-52.0, 54.0), (-52.0, 44.0), (-52.0, 34.0)]
BUZZ_C = (52.0, 44.0)
BUZZ_D = 12.2
TRAY_Z = 24.0
TRAY_T = 2.2
TRAY_BOSS = [(-58.0, 24.0), (58.0, 24.0)]
ESP = (55.0, 28.3)
ESP_C = (0.0, 40.0)
USB_Z = 31.0
APEX_BOSS = (0.0, 172.3)
DOVE_X = (-40.0, 40.0)
DOOR_MAG = [(-34.0, 46.0), (34.0, 46.0), (-16.0, 104.0), (16.0, 104.0)]
FIN_Z = D + 3.2 + 0.3
HUB_Y = -15.0
HUB_Z = D / 2


def tri_pts():
    return [(-B, YB), (B, YB), (0.0, A)]


SAG = 0.0


def chord(sign):
    p0 = cq.Vector(sign * B, YB, 0)
    p1 = cq.Vector(0, A, 0)
    u = (p1 - p0).normalized()
    n = cq.Vector(u.y, -u.x, 0) if sign > 0 else cq.Vector(-u.y, u.x, 0)
    return p0, p1, u, n


def bow(t):
    return SAG * 4.0 * t * (1.0 - t)


def side_point(sign, t, inset=0.0):
    p0, p1, u, n = chord(sign)
    return p0 + (p1 - p0) * t + n * (R + bow(t) - inset), u, n


def outline(off=0.0, z0=0.0, h=1.0):
    mr = side_point(1, 0.5)[0] - chord(1)[3] * R
    ml = side_point(-1, 0.5)[0] - chord(-1)[3] * R
    if SAG <= 0:
        w = cq.Workplane("XY").workplane(offset=z0).polyline(tri_pts()).close()
    else:
        w = (cq.Workplane("XY").workplane(offset=z0).moveTo(-B, YB).lineTo(B, YB)
             .threePointArc((mr.x, mr.y), (0.0, A)).threePointArc((ml.x, ml.y), (-B, YB)).close())
    return w.offset2D(R + off).extrude(h)


def side_frame(sign):
    p0, p1, u, n = chord(sign)
    L = (p1 - p0).Length
    m = side_point(sign, 0.5)[0]
    return m - u * (L / 2), m + u * (L / 2), u, n


def cyl_axis(p, d, r, length):
    return cq.Workplane(obj=cq.Solid.makeCylinder(r, length, p, d))


def box(cx, cy, z0, w, h, height):
    return cq.Workplane("XY").box(w, h, height, centered=(True, True, False)).translate((cx, cy, z0))


def rrect(w, h, r, z0, height, cx=0.0, cy=0.0):
    r = min(r, w / 2 - 0.01, h / 2 - 0.01)
    return (cq.Workplane("XY").workplane(offset=z0).center(cx, cy)
            .sketch().rect(w, h).vertices().fillet(r).finalize().extrude(height))


def disc(cx, cy, z0, r, h, ri=0.0):
    w = cq.Workplane("XY").workplane(offset=z0).center(cx, cy).circle(r)
    if ri > 0:
        w = w.circle(ri)
    return w.extrude(h)


def text_solid(txt, size, cx, cy, z0, depth, mirror=False, angle=0.0):
    kw = {"fontPath": FONT} if FONT else {}
    t = (cq.Workplane("XY").workplane(offset=z0)
         .text(txt, size, depth, combine=False, halign="center", valign="center", **kw))
    if mirror:
        t = t.mirror("YZ")
    if angle:
        t = t.rotate((0, 0, 0), (0, 0, 1), angle)
    return t.translate((cx, cy, 0))


def corner_guides(cx, cy, w, h, z0, height, leg=6.0, t=1.6, gap=0.3):
    hw, hh = w / 2 + gap, h / 2 + gap
    g = None
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = box(cx + sx * (hw + t / 2), cy + sy * (hh - leg / 2 + t), z0, t, leg + t, height)
            b = box(cx + sx * (hw - leg / 2 + t), cy + sy * (hh + t / 2), z0, leg + t, t, height)
            piece = a.union(b)
            g = piece if g is None else g.union(piece)
    return g


def hinge_geom():
    q0, q1, u, n = side_frame(-1)
    L = (q1 - q0).Length
    e = 1.6
    base = q0 + n * e + cq.Vector(0, 0, D)
    segs = []
    margin, gap, k = (L - 84.0) / 2, 0.5, 5
    seg = (L - 2 * margin - (k - 1) * gap) / k
    for i in range(k):
        s0 = margin + i * (seg + gap)
        segs.append((s0, seg, "body" if i % 2 == 0 else "door"))
    return base, u, n, L, segs


KR, KH, KC = 3.2, 1.05, 3.65


def hinge_knuckles(owner):
    base, u, n, L, segs = hinge_geom()
    out = None
    for s0, sl, who in segs:
        if who != owner:
            continue
        p = base + u * s0
        k = cyl_axis(p, u, KR, sl)
        if owner == "body":
            pts = [p - n * 6.0 - cq.Vector(0, 0, 6.0), p - n * 6.0, p, p - cq.Vector(0, 0, 6.0)]
            web = cq.Workplane(obj=cq.Solid.extrudeLinear(
                cq.Wire.makePolygon([cq.Vector(*v.toTuple()) for v in pts], close=True), [], u * sl))
            k = k.union(web)
        else:
            pts = [p - n * 6.0, p, p + cq.Vector(0, 0, DOOR), p - n * 6.0 + cq.Vector(0, 0, DOOR)]
            ear = cq.Workplane(obj=cq.Solid.extrudeLinear(
                cq.Wire.makePolygon([cq.Vector(*v.toTuple()) for v in pts], close=True), [], u * sl))
            k = k.union(ear)
        out = k if out is None else out.union(k)
    return out


def hinge_clear(owner):
    base, u, n, L, segs = hinge_geom()
    out = None
    for s0, sl, who in segs:
        if who != owner:
            continue
        p = base + u * (s0 - 0.35)
        c = cyl_axis(p, u, KC, sl + 0.7)
        out = c if out is None else out.union(c)
    return out


def hinge_web_clear():
    base, u, n, L, segs = hinge_geom()
    out = None
    for s0, sl, who in segs:
        if who != "body":
            continue
        p = base + u * (s0 - 0.4)
        pts = [p - n * 6.8 - cq.Vector(0, 0, 7.0), p - n * 6.8 + cq.Vector(0, 0, 0.05), p + cq.Vector(0, 0, 0.05), p - cq.Vector(0, 0, 7.0)]
        w = cq.Workplane(obj=cq.Solid.extrudeLinear(
            cq.Wire.makePolygon([cq.Vector(*v.toTuple()) for v in pts], close=True), [], u * (sl + 0.8)))
        out = w if out is None else out.union(w)
    return out


def hinge_pin_hole():
    base, u, n, L, segs = hinge_geom()
    return cyl_axis(base + u * 2.0, u, KH, L - 4.0)


def magnet_spots():
    pts = []
    for t in (0.22, 0.72):
        p = side_point(1, t, T + 5.2)[0]
        pts.append((p.x, p.y))
    return pts


def reader_body():
    s = outline(0, 0, D)
    s = s.faces("<Z").edges().fillet(5.0)
    s = s.faces(">Z").edges().fillet(0.8)
    s = s.cut(outline(-T, TF, D))
    lens = disc(*LENS, -1, 4.4, TF + 2)
    s = s.cut(lens)
    s = s.cut(rrect(TRACK[0], TRACK[1], 3.0, -0.1, VIS_T + 0.1, TRACK_X, LENS[1]))
    s = s.cut(rrect(TFT_WIN[2] + TFT_BEZ + 0.3, TFT_WIN[3] + TFT_BEZ + 0.3, 4.4, -0.1, 1.1, TFT_WIN[0], TFT_WIN[1]))
    s = s.cut(rrect(TRACK[0] + 2.0, TRACK[1] + 2.6, 3.0, VIS_T - 0.01, 0.8, TRACK_X, LENS[1]))
    s = s.union(rrect(TRACK[0] + 8.0, TRACK[1] + 5.0, 4.0, TF - 0.01, 1.2, TRACK_X, LENS[1] + 0.5))
    s = s.cut(disc(*LENS, -1, 4.4, TF + 4))
    s = s.cut(rrect(TFT_WIN[2], TFT_WIN[3], 1.6, -1, TF + 2, TFT_WIN[0], TFT_WIN[1]))
    s = s.cut(disc(*NFC_C, -0.1, ARO[1] / 2 + 0.15, 1.6, ARO[0] / 2 - 0.15))
    s = s.cut(disc(*NFC_C, -0.1, DIFF_RECESS / 2 + 0.2, 1.45))
    s = s.cut(disc(*NFC_C, -1, DIFF_HOLE / 2, TF + 2))
    collar = disc(*NFC_C, TF, DIFF_HOLE / 2 + 4.0, 3.2, DIFF_HOLE / 2)
    collar = collar.cut(disc(*NFC_C, TF - 0.01, DIFF_HOLE / 2 + 3.4, 1.61, DIFF_HOLE / 2 - 0.1))
    for k in range(3):
        a = math.radians(90 + k * 120)
        cx, cy = NFC_C[0] + math.cos(a) * (DIFF_HOLE / 2 + 1.5), NFC_C[1] + math.sin(a) * (DIFF_HOLE / 2 + 1.5)
        notch = box(0, 0, -1, 9.0, 5.0, TF + 4.8).rotate((0, 0, 0), (0, 0, 1), math.degrees(a) - 90).translate((cx, cy, 0))
        s = s.cut(notch)
        collar = collar.cut(notch)
        b = math.radians(90 + k * 120 - 18)
        bx, by = NFC_C[0] + math.cos(b) * (DIFF_HOLE / 2 + 1.6), NFC_C[1] + math.sin(b) * (DIFF_HOLE / 2 + 1.6)
        collar = collar.union(disc(bx, by, TF + 0.9, 0.8, 0.75))
    s = s.union(collar)
    for (x, y) in LED_POS:
        s = s.cut(disc(x, y, -1, 2.0, TF + 2))
        s = s.cut(disc(x, y, -0.1, 3.2, 0.7, 2.0))
        s = s.union(disc(x, y, TF, 4.2, 6.0, 2.6))
    for i, (dx, dy) in enumerate([(0, 0)] + [(4.2 * math.cos(math.radians(a)), 4.2 * math.sin(math.radians(a))) for a in range(0, 360, 60)]):
        s = s.cut(disc(BUZZ_C[0] + dx, BUZZ_C[1] + dy, -1, 0.95, TF + 2))
    s = s.union(disc(*BUZZ_C, TF, BUZZ_D / 2 + 1.4, 7.0, BUZZ_D / 2))
    s = s.union(corner_guides(*TFT_C, *TFT_BOARD, TF, 6.0, leg=7.0, gap=0.4))
    s = s.union(box(0, 129.0, TF + TFT_GLASS[2] + 1.8, 2 * (TFT_BOARD[0] / 2 + 0.4 + 1.6), 4.0, CAM_Z - (TF + TFT_GLASS[2] + 1.8)))
    s = s.union(corner_guides(*NFC_C, *PN532, TF + 3.2, 4.2, leg=6.0, gap=0.35))
    for sx in (-1, 1):
        for sy in (-1, 1):
            ang = math.atan2(sy * (PN532[1] / 2 + 1.15), sx * (PN532[0] / 2 + 1.15))
            px, py = NFC_C[0] + math.cos(ang) * 32.0, NFC_C[1] + math.sin(ang) * 32.0
            s = s.union(disc(px, py, TF, 1.8, 3.25))
    cw, ch = CAM_BOARD[0], CAM_BOARD[1]
    ccy = LENS[1] + ch / 2 - 12.25
    cam_rails = corner_guides(LENS[0], ccy, cw, ch, CAM_Z - 0.01, 4.0, leg=6.0, gap=0.4)
    shelf = None
    for sx in (-1, 1):
        p = disc(LENS[0] + sx * (cw / 2 - 2.0), ccy + (ch / 2 - 2.2), TF, 1.8, CAM_Z - TF)
        shelf = p if shelf is None else shelf.union(p)
    s = s.union(cam_rails).union(shelf)
    for (x, y) in TRAY_BOSS:
        s = s.union(disc(x, y, TF, 3.6, TRAY_Z - TF))
        s = s.cut(disc(x, y, TRAY_Z - 6.5, 1.5, 7))
    s = s.union(disc(*APEX_BOSS, TF, 3.6, D - TF - 0.2))
    s = s.cut(disc(*APEX_BOSS, D - 6.5, 1.5, 7))
    for (x, y) in magnet_spots():
        s = s.union(disc(x, y, D - 10.0, 5.2, 10.0))
        s = s.union(box(x + 3.5, y, D - 10.0, 7.0, 10.4, 10.0).intersect(outline(-T + 0.01, D - 10.0, 10.0)))
        s = s.cut(disc(x, y, D - 3.2, 3.15, 4))
    for x in DOVE_X:
        s = s.union(box(x, T + 2.2, 7.0, 26.0, 4.4, D - 7.0).translate((0, 0, 0)))
    for x in DOVE_X:
        s = s.cut(cq.Workplane(obj=cq.Solid.makeCone(5.0, 3.0, 5.0, cq.Vector(x, -0.01, D / 2), cq.Vector(0, 1, 0))))
    s = s.cut(rrect(9.6, 3.8, 1.6, 0, 1, 0, 0).rotate((0, 0, 0), (1, 0, 0), 90).translate((0, 3.0, USB_Z)))
    s = s.cut(box(0, -1, USB_Z - 1.9, 9.6, 8.0, 3.8).translate((0, 2.0, 0)))
    s = s.union(usb_holder())
    s = s.cut(band_channel())
    s = s.cut(band_vents())
    s = s.cut(hinge_clear("door"))
    s = s.union(hinge_knuckles("body"))
    s = s.cut(hinge_pin_hole())
    s = s.cut(sideline_groove())
    return s


_FP = {}


def front_parts():
    if "v" not in _FP:
        _FP["v"] = split_front(reader_body())
    return _FP["v"]


BAND_Z = (11.0, 35.0)
BAND_D = 1.3
BAND_Y = 14.0


def band_region(o_out, o_in, z0, z1, ymin):
    r = outline(o_out, z0, z1 - z0).cut(outline(o_in, z0 - 0.1, z1 - z0 + 0.2))
    return r.intersect(box(0, 100 + ymin, z0 - 1, 400, 200, z1 - z0 + 2))


def band_channel():
    return band_region(1.0, -BAND_D, BAND_Z[0], BAND_Z[1], BAND_Y)


def band_vents():
    v = None
    for sign in (1, -1):
        for t in (0.36, 0.46, 0.56, 0.66):
            p, u, n = side_point(sign, t)
            ang = math.degrees(math.atan2(u.y, u.x))
            for dz in (15.0, 20.0, 25.0, 30.0):
                slot = box(0, 0, -0.8, 9.0, 8.0, 1.6).rotate((0, 0, 0), (0, 0, 1), ang).translate((p.x, p.y, dz))
                v = slot if v is None else v.union(slot)
    return v


def band():
    b = band_region(-0.05, -BAND_D + 0.2, BAND_Z[0] + 0.25, BAND_Z[1] - 0.25, BAND_Y + 0.3)
    for z in (15.0, 20.0, 25.0, 30.0):
        b = b.cut(band_region(0.5, -0.45, z - 0.5, z + 0.5, BAND_Y - 5))
    b = b.cut(band_vents())
    return b


FACE_IN, FACE_LINE = 7.2, 6.2
FACE_T = 1.0


def face_slab(o):
    return outline(-o, -0.5, FACE_T + 0.5)


def split_front(s):
    line = s.intersect(face_slab(FACE_LINE).cut(face_slab(FACE_IN)).intersect(outline(0, -1, 0.6 + 1)))
    return s.cut(line), None, line


def sideline_groove():
    g = outline(0.5, D - 6.0, 0.8).cut(outline(-0.6, D - 6.1, 1.0))
    return g


def dovetail(x, z0, z1, y0, female=False):
    c = 0.25 if female else 0.0
    wb, wt, h = 12.0 + 2 * c, 16.0 + 2 * c, 4.2 + c
    pts = [(x - wb / 2, y0 - (1.0 if female else 0.0)), (x + wb / 2, y0 - (1.0 if female else 0.0)),
           (x + wt / 2, y0 + h), (x - wt / 2, y0 + h)]
    if female:
        pts = [(x - wb / 2, -1.0), (x + wb / 2, -1.0), (x + wb / 2, 0.0), (x + wt / 2, h), (x - wt / 2, h), (x - wb / 2, 0.0)]
    return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)


def usb_holder():
    h = box(0, T + 6.0, USB_Z - 7.0, 16.0, 12.0, 14.0)
    h = h.cut(box(0, T + 6.0, USB_Z - 5.6, 12.4, 13.0, 11.2))
    h = h.cut(box(0, T + 1.5, USB_Z - 1.9, 9.6, 4.0, 3.8))
    return h


def door():
    p = outline(0, D, DOOR)
    p = p.faces(">Z").edges().fillet(1.2)
    lip = outline(-T - CLR, D - 2.4, 2.4).cut(outline(-T - CLR - 1.6, D - 2.5, 2.6))
    for (x, y) in magnet_spots():
        lip = lip.cut(disc(x, y, D - 3.0, 6.0, 3.1))
        lip = lip.cut(box(x + 3.5, y, D - 3.0, 8.0, 12.0, 3.1))
    lip = lip.cut(disc(*APEX_BOSS, D - 3.0, 4.6, 3.1))
    usb_clear = box(0, T + 6.0, D - 3.0, 18.0, 14.0, 3.1)
    lip = lip.cut(usb_clear)
    for x in DOVE_X:
        lip = lip.cut(box(x, T + 2.2, D - 3.0, 27.0, 6.0, 3.1))
    lip = lip.cut(hinge_web_clear())
    p = p.union(lip)
    flat, pitch = 12.0, 15.0
    r = flat / math.sqrt(3)
    cy0 = 46.0
    pts = []
    for j in range(-6, 14):
        for i in range(-9, 10):
            x = i * pitch + (pitch / 2 if j % 2 else 0)
            y = cy0 + j * pitch * math.sqrt(3) / 2
            vs = [(x + r * math.cos(math.radians(60 * k)), y + r * math.sin(math.radians(60 * k))) for k in range(6)]
            if inside_vent(x, y) and all(inside_vent(vx, vy) for vx, vy in vs):
                pts.append((x, y))
    if pts:
        panal = cq.Workplane("XY").workplane(offset=D - 1).pushPoints(pts).polygon(6, 2 * r).extrude(DOOR + 2)
        p = p.cut(panal)
    for (x, y) in magnet_spots():
        p = p.cut(disc(x, y, D - 0.01, 3.15, 3.0 - 0.6 + 0.01))
    for (x, y) in DOOR_MAG:
        p = p.union(disc(x, y, D - 3.0, 5.0, 3.01))
        p = p.cut(disc(x, y, D + DOOR - 3.1, 3.15, 3.2))
    p = p.cut(disc(*APEX_BOSS, D - 1, 1.2, DOOR + 2))
    p = p.cut(disc(*APEX_BOSS, D + DOOR - 1.4, 2.3, 2))
    q0, q1, u, n = side_frame(1)
    m = q0 + (q1 - q0) * 0.47 + n * 1.0
    p = p.cut(cq.Workplane(obj=cq.Solid.makeCylinder(5.0, 16.0, cq.Vector(m.x, m.y, D + DOOR + 1.4) - u * 8.0, u)))
    p = p.cut(text_solid("N.A.V.I", 9.0, 0, 22.0, D + DOOR - 0.6, 1.0))
    p = p.cut(text_solid("LECTOR NFC  ·  ESP32  ·  v1.5", 3.4, 0, 12.0, D + DOOR - 0.5, 1.0))
    p = p.cut(hinge_clear("body"))
    p = p.union(hinge_knuckles("door"))
    p = p.cut(hinge_pin_hole())
    return p


def inside_vent(x, y):
    q = [(-B, YB), (B, YB), (0.0, A)]
    inset = 13.0
    for i in range(3):
        (x0, y0), (x1, y1) = q[i], q[(i + 1) % 3]
        ex, ey = x1 - x0, y1 - y0
        ln = math.hypot(ex, ey)
        cross = (ex * (y - y0) - ey * (x - x0)) / ln
        if cross < inset - R + 4.0 + (6.0 if i == 0 else 0.0):
            return False
    if y < 34.0 or y > 150.0:
        return False
    for (mx, my) in magnet_spots():
        if math.hypot(x - mx, y - my) < 11.0:
            return False
    if math.hypot(x - APEX_BOSS[0], y - APEX_BOSS[1]) < 9.0:
        return False
    for (mx, my) in DOOR_MAG:
        if math.hypot(x - mx, y - my) < 9.5:
            return False
    return True


def diffuser():
    f = disc(*NFC_C, -0.0, DIFF_RECESS / 2 - 0.25, 1.3)
    f = f.union(disc(*NFC_C, 1.3, DIFF_HOLE / 2 - 0.3, TF - 1.3 + 0.2))
    f = f.union(disc(*NFC_C, TF + 0.2, DIFF_HOLE / 2 - 0.3, 1.2, DIFF_HOLE / 2 - 2.0))
    for k in range(3):
        a = math.radians(90 + k * 120 - 32)
        lug = box(0, 0, TF + 0.2, 8.0, 3.6, 1.2).rotate((0, 0, 0), (0, 0, 1), math.degrees(a) - 90)
        lug = lug.translate((NFC_C[0] + math.cos(a) * (DIFF_HOLE / 2 + 1.0), NFC_C[1] + math.sin(a) * (DIFF_HOLE / 2 + 1.0), 0))
        f = f.union(lug)
    for r in (8.0, 14.0, 20.0, 26.0):
        f = f.cut(disc(*NFC_C, -0.1, r + 0.5, 0.45, r - 0.5))
    for k in range(2):
        a = math.radians(k * 180)
        gx, gy = NFC_C[0] + math.cos(a) * (DIFF_RECESS / 2 - 3.0), NFC_C[1] + math.sin(a) * (DIFF_RECESS / 2 - 3.0)
        f = f.cut(rrect(2.2, 8.0, 1.0, -0.1, 0.8, gx, gy))
    f = f.cut(waves_icon(NFC_C[0], NFC_C[1], 0.5))
    return f


def waves_icon(cx, cy, depth):
    shape = disc(cx - 5.0, cy, -0.1, 1.6, depth + 0.1)
    for r in (4.5, 8.0, 11.5):
        ring = disc(cx - 5.0, cy, -0.1, r + 0.8, depth + 0.1, r - 0.8)
        wedge = (cq.Workplane("XY").workplane(offset=-0.1)
                 .polyline([(cx - 5.0, cy), (cx - 5.0 + 20 * math.cos(math.radians(40)), cy + 20 * math.sin(math.radians(40))),
                            (cx - 5.0 + 20 * math.cos(math.radians(-40)), cy + 20 * math.sin(math.radians(-40)))])
                 .close().extrude(depth + 0.1))
        shape = shape.union(ring.intersect(wedge))
    return shape


def aro():
    return disc(*NFC_C, -0.0, ARO[1] / 2 - 0.15, 1.5, ARO[0] / 2 + 0.15)


def shutter(pos=0.0):
    cw = TRACK[0] - 12.4
    s = rrect(cw, TRACK[1] - 0.6, 2.7, 0.0, VIS_T, 0, 0)
    s = s.union(rrect(cw, TRACK[1] + 2.0, 3.0, VIS_T, 0.7, 0, 0))
    for dx in (-3.0, -1.5, 0.0, 1.5, 3.0):
        s = s.cut(box(dx, 0, -0.1, 0.6, 7.0, 0.45))
    s = s.union(disc(0, TRACK[1] / 2 + 0.7, VIS_T + 0.1, 0.5, 0.6))
    x0 = TRACK_X - TRACK[0] / 2 + cw / 2 + 0.3
    return s.translate((x0 + pos, LENS[1], 0))


def bezel():
    w, h = TFT_WIN[2] + TFT_BEZ, TFT_WIN[3] + TFT_BEZ
    b = rrect(w, h, 4.2, 0.0, 1.0, TFT_WIN[0], TFT_WIN[1])
    b = b.cut(rrect(TFT_WIN[2] + 0.2, TFT_WIN[3] + 0.2, 1.7, -1, 3, TFT_WIN[0], TFT_WIN[1]))
    b = b.cut(rrect(TFT_WIN[2] + 2.2, TFT_WIN[3] + 2.2, 2.6, -0.01, 0.4, TFT_WIN[0], TFT_WIN[1]))
    b = b.faces("<Z").edges().fillet(0.3)
    for sx in (-1, 1):
        b = b.cut(disc(TFT_WIN[0] + sx * (w / 2 - 1.7), TFT_WIN[1] - h / 2 + 1.7, -0.1, 0.6, 0.4))
    return b


def light_pipe(p):
    return disc(p[0], p[1], 0.0, 1.9, 5.5).union(disc(p[0], p[1], 0.0, 3.0, 0.55))


def tray():
    t = rrect(126.0, 38.0, 8.0, TRAY_Z, TRAY_T, 0, ESP_C[1])
    for (x, y) in TRAY_BOSS:
        t = t.cut(disc(x, y, TRAY_Z - 1, 1.2, TRAY_T + 2))
        t = t.cut(disc(x, y, TRAY_Z + TRAY_T - 1.2, 2.2, 2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = ESP_C[0] + sx * (ESP[0] / 2 - 2.5), ESP_C[1] + sy * (ESP[1] / 2 - 2.5)
            t = t.union(disc(px, py, TRAY_Z + TRAY_T, 2.4, 3.0, 1.0))
    t = t.union(corner_guides(*ESP_C, *ESP, TRAY_Z + TRAY_T - 0.01, 5.0, leg=6.0, t=1.4, gap=0.4))
    for x in (-36.0, 36.0):
        t = t.cut(rrect(9.0, 22.0, 3.0, TRAY_Z - 1, TRAY_T + 2, x, ESP_C[1]))
    for x in (-46.0, 46.0):
        for y in (ESP_C[1] - 10.0, ESP_C[1] + 10.0):
            t = t.cut(box(x, y, TRAY_Z - 1, 4.0, 1.8, TRAY_T + 2))
    t = t.cut(text_solid("ESP32", 4.0, 0, ESP_C[1], TRAY_Z + TRAY_T - 0.4, 0.6))
    cap = disc(-46.0, ESP_C[1], TRAY_Z + TRAY_T, 6.0, 4.0, 5.2)
    return t.union(cap.cut(box(-46.0, ESP_C[1], TRAY_Z + TRAY_T - 0.1, 2.0, 14, 5)))


BASE_TOP = -42.0
BASE_H = 10.0
BASE_W, BASE_DP = 254.0, 108.0
TREE_X = 112.0
TREE_YAW = -40.0
HUB_X0, HUB_X1 = 58.0, 66.0
ARM_T = 8.0


def xcyl(x0, x1, r, y=HUB_Y, z=HUB_Z):
    return cyl_axis(cq.Vector(x0, y, z), cq.Vector(1, 0, 0), r, x1 - x0)


def teeth(x, sx, n=24, r0=5.0, r1=10.0, h=1.2, w=2.2):
    t = None
    for k in range(n):
        a = 360.0 / n * k
        b = (cq.Workplane("XY").box(h, w, r1 - r0, centered=(False, True, False))
             .translate((0, 0, r0)).rotate((0, 0, 0), (1, 0, 0), a))
        if sx < 0:
            b = b.mirror("YZ")
        b = b.translate((x, HUB_Y, HUB_Z))
        t = b if t is None else t.union(b)
    return t


def stand_cradle():
    zf1 = FIN_Z + 10.0
    c = (cq.Workplane("XY").box(2 * HUB_X0 + 4.0, 9.0, zf1 + 1.0, centered=(True, False, False))
         .translate((0, -9.0, -1.0)))
    c = c.edges("|Y").fillet(5.0)
    c = c.faces(">Y").edges().fillet(1.0)
    lip = (cq.Workplane("XY").box(90.0, 5.0, 1.9, centered=(True, False, False)).translate((0, -1.0, -2.0)))
    c = c.union(lip.edges("|Z").fillet(1.0))
    for x in DOVE_X:
        c = c.union(cq.Workplane(obj=cq.Solid.makeCone(4.7, 2.7, 4.6, cq.Vector(x, -0.01, D / 2), cq.Vector(0, 1, 0))))
    fin = (cq.Workplane("XY").workplane(offset=FIN_Z)
           .polyline([(-46.0, 0.0), (46.0, 0.0), (20.0, 116.0), (-20.0, 116.0)]).close().offset2D(6.0).extrude(10.0))
    fin = fin.intersect(box(0, 99.0, FIN_Z - 1, 300, 202.0, 14))
    fin = fin.edges(">Z").fillet(2.5)
    g = (cq.Workplane("YZ").workplane(offset=-4.0)
         .polyline([(-0.5, zf1 - 1.0), (60.0, zf1 - 1.0), (-0.5, zf1 + 13.0)]).close().extrude(8.0))
    for x in (-30.0, 30.0):
        fin = fin.union(g.translate((x, 0, 0)))
    c = c.union(fin)
    for (x, y) in DOOR_MAG:
        c = c.cut(disc(x, y, FIN_Z - 0.01, 3.15, 3.2))
    c = c.cut(text_solid("N.A.V.I", 7.0, 0, 70.0, zf1 - 0.6, 1.0))
    c = c.cut(box(0, 6.0, FIN_Z - 1, 15.0, 14.0, 12.0))
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (HUB_X0 - 6.0), sx * HUB_X1))
        c = c.union(xcyl(x0, x1, 10.5))
        neck = box(sx * (HUB_X0 - 1.0), (HUB_Y - 4.5) / 2, HUB_Z - 10.5, 14.0, abs(HUB_Y) - 4.5, 21.0)
        c = c.union(neck)
        if sx > 0:
            c = c.union(teeth(HUB_X1, sx, h=0.8))
        a0, a1 = sorted((sx * (HUB_X0 - 8.0), sx * (HUB_X1 + 2.0)))
        c = c.cut(xcyl(a0, a1, 1.75))
        n0, n1 = sorted((sx * (HUB_X0 - 8.0), sx * (HUB_X0 - 1.0)))
        c = c.cut(xcyl(n0, n1, 2.05))
    c = c.cut(cyl_axis(cq.Vector(0, 2.0, USB_Z), cq.Vector(0, -1, 0), 4.2, 40.0))
    c = c.cut(box(0, -4.5, USB_Z, 8.4, 9.2, D))
    return c


def arm(sx):
    zc = HUB_Z
    x0 = sx * (HUB_X1 + 0.2) if sx > 0 else -(HUB_X1 + 0.2) - ARM_T
    prof = (cq.Workplane("YZ").workplane(offset=x0)
            .moveTo(BASE_TOP - 1.0, zc - 26.0).lineTo(BASE_TOP - 1.0, zc + 26.0)
            .threePointArc((BASE_TOP + 8.0, zc + 16.0), (HUB_Y - 6.0, zc + 11.5))
            .threePointArc((HUB_Y + 12.0, zc), (HUB_Y - 6.0, zc - 11.5))
            .threePointArc((BASE_TOP + 8.0, zc - 16.0), (BASE_TOP - 1.0, zc - 26.0))
            .close().extrude(ARM_T))
    return prof


def stand_yoke():
    base = (cq.Workplane("XZ").workplane(offset=-BASE_TOP)
            .center(0, HUB_Z).sketch().rect(BASE_W, BASE_DP).vertices().fillet(26.0).finalize()
            .extrude(BASE_H))
    base = base.faces(">Y").edges().fillet(4.0)
    base = base.faces("<Y").edges().chamfer(1.2)
    y = base
    for sx in (-1, 1):
        y = y.union(arm(sx))
        xa = sx * (HUB_X1 + 0.2)
        x0, x1 = sorted((xa, xa + sx * ARM_T))
        y = y.union(xcyl(x0, x1, 12.0))
        if sx > 0:
            y = y.cut(teeth(HUB_X1 - 0.2, sx, h=1.2, r0=4.6, r1=10.4, w=2.7))
        c0, c1 = sorted((sx * HUB_X1, sx * (HUB_X1 + ARM_T + 4.0)))
        y = y.cut(xcyl(c0, c1, 1.75))
    zf = HUB_Z - BASE_DP / 2 + 13.0
    ledge = (cq.Workplane("YZ").workplane(offset=-80.0)
             .polyline([(BASE_TOP - 0.5, zf - 8.0), (BASE_TOP - 0.5, zf + 8.0), (BASE_TOP + 9.0, zf + 6.0), (BASE_TOP + 9.0, zf - 4.0)])
             .close().extrude(160.0))
    ledge = ledge.edges("|X").fillet(1.5)
    y = y.union(ledge)
    slot = (box(0, 12.0, -1.7, 152.0, 24.0, 3.4).rotate((0, 0, 0), (1, 0, 0), 18.0)
            .translate((0, BASE_TOP - 1.0, zf)))
    y = y.cut(slot)
    y = y.cut(rrect(12.0, 36.0, 5.0, 0, 1, 0, 0).rotate((0, 0, 0), (1, 0, 0), 90)
              .translate((0, BASE_TOP + 0.6, HUB_Z + 14.0)).translate((0, 0, 0)))
    y = y.cut(box(0, BASE_TOP - BASE_H + 2.0, HUB_Z + 14.0, 10.0, 4.4, 60.0))
    dish = (cq.Workplane("XZ").workplane(offset=-BASE_TOP - 0.01).center(-100.0, HUB_Z + 4.0)
            .sketch().rect(48.0, 80.0).vertices().fillet(16.0).finalize().extrude(2.6))
    y = y.cut(dish)
    y = y.cut(tree_socket())
    for sx in (-1, 1):
        for sz in (-1, 1):
            y = y.cut(cq.Workplane("XZ").workplane(offset=-(BASE_TOP - BASE_H) - 1.2)
                      .center(sx * 78.0, HUB_Z + sz * 34.0).circle(7.2).extrude(1.3))
    y = y.cut(text_solid("N.A.V.I  ·  ASISTENCIA NFC", 4.2, 0, 0, 0, 0.6)
              .rotate((0, 0, 0), (1, 0, 0), -90).translate((0, BASE_TOP + 0.01 - 0.6 + 0.6, HUB_Z + 40.0)))
    return y


def tree_socket():
    top = BASE_TOP + 0.01
    s = cq.Workplane(obj=cq.Solid.makeCylinder(8.25, 6.8, cq.Vector(TREE_X, top, HUB_Z), cq.Vector(0, -1, 0)))
    s = s.union(cq.Workplane(obj=cq.Solid.makeCylinder(10.3, 2.8, cq.Vector(TREE_X, top - 2.6, HUB_Z), cq.Vector(0, -1, 0))))
    s = s.union(cq.Workplane(obj=cq.Solid.makeCone(11.4, 8.25, 1.2, cq.Vector(TREE_X, top, HUB_Z), cq.Vector(0, -1, 0))))
    for k in (0, 180):
        a = math.radians(k + TREE_YAW)
        sl = box(0, 0, 0, 22.0, 4.4, 5.6).rotate((0, 0, 0), (1, 0, 0), 90).translate((0, top + 0.01, 0))
        sl = sl.rotate((0, 0, 0), (0, 1, 0), k + TREE_YAW).translate((TREE_X, 0, HUB_Z))
        s = s.union(sl)
    return s


def knob(sx):
    xa = sx * (HUB_X1 + 0.2 + ARM_T)
    x0, x1 = sorted((xa, xa + sx * 8.0))
    k = xcyl(x0, x1, 9.5)
    for i in range(14):
        a = math.radians(i * 360.0 / 14)
        g0, g1 = sorted((xa, xa + sx * 9.0))
        k = k.cut(xcyl(g0 - 0.5, g1 + 0.5, 1.4, HUB_Y + math.cos(a) * 9.9, HUB_Z + math.sin(a) * 9.9))
    k = k.cut(xcyl(x0 - 1, x1 + 1, 1.75))
    h0, h1 = sorted((xa + sx * 4.5, xa + sx * 9.0))
    k = k.cut(xcyl(h0, h1, 3.1))
    k = k.cut(xcyl(min(x0, x1) + (0 if sx > 0 else -0.01) + (7.4 if sx > 0 else 0), max(x0, x1) + (0.1 if sx > 0 else -7.4), 7.0).cut(xcyl(x0 - 1, x1 + 1, 6.0)))
    return k


def name_plate(txt="3.º MECATRÓNICA A"):
    p = box(0, 11.0, -1.5, 150.0, 22.0, 3.0)
    p = p.edges("|Z").fillet(1.5)
    p = p.cut(text_solid(txt, 7.0, 0, 13.5, -1.6, 1.0, mirror=True))
    zf = HUB_Z - BASE_DP / 2 + 13.0
    p = p.rotate((0, 0, 0), (1, 0, 0), 18.0)
    return p.translate((0, BASE_TOP - 0.5, zf))


def llavero_delta():
    k = (cq.Workplane("XY").polyline([(-11.0, 0.0), (11.0, 0.0), (0.0, 19.0)]).close().offset2D(6.5).extrude(4.2))
    k = k.faces(">Z").edges().fillet(1.6)
    k = k.cut(cq.Workplane("XY").workplane(offset=-0.1).center(0, 6.5).circle(12.9).extrude(1.1))
    for x in (-3.4, 3.4):
        k = k.cut(rrect(3.2, 7.0, 1.59, 3.6, 1.0, x, 7.0))
    k = k.cut(disc(0, 21.5, -1, 2.2, 7))
    return k


def llavero_ojos():
    e = None
    for x in (-3.4, 3.4):
        p = rrect(3.0, 6.8, 1.49, 3.6, 0.6, x, 7.0)
        e = p if e is None else e.union(p)
    return e


def m_pn532():
    b = box(NFC_C[0], NFC_C[1], PN532_Z, PN532[0], PN532[1], 1.6)
    b = b.union(box(NFC_C[0] + 8, NFC_C[1] - 8, PN532_Z + 1.6, 7, 7, 1.2))
    b = b.union(box(NFC_C[0] - PN532[0] / 2 + 3.5, NFC_C[1], PN532_Z + 1.6, 2.5, 20.0, 9.0))
    return b


def m_tft():
    g = box(TFT_WIN[0], TFT_WIN[1], TF + 0.05, TFT_GLASS[0], TFT_GLASS[1], TFT_GLASS[2])
    b = box(*TFT_C, TF + 0.05 + TFT_GLASS[2], TFT_BOARD[0], TFT_BOARD[1], 1.6)
    con = box(TFT_C[0], TFT_C[1] - TFT_BOARD[1] / 2 + 4.0, TF + TFT_GLASS[2] + 1.65, 10.0, 4.5, 4.5)
    return g.union(b).union(con)


def m_tft_screen():
    return box(TFT_WIN[0], TFT_WIN[1], TF + 0.0, TFT_WIN[2] + 0.2, TFT_WIN[3] + 0.2, 0.04)


def m_cam():
    cw, ch, ct = CAM_BOARD
    ccy = LENS[1] + ch / 2 - 12.25
    b = box(LENS[0], ccy, CAM_Z, cw, ch, ct)
    sh = box(LENS[0], ccy + 4.0, CAM_Z - 3.0, 18.0, 25.5, 3.0)
    cm = box(LENS[0], LENS[1], TF + 2.6, 8.5, 8.5, CAM_Z - 3.0 - TF - 2.6)
    ln = disc(*LENS, TF + 0.4, 3.6, 2.2)
    hdr = box(LENS[0] - cw / 2 + 1.27, ccy - 3.0, CAM_Z + ct, 2.5, 20.3, 8.5).union(
        box(LENS[0] + cw / 2 - 1.27, ccy - 3.0, CAM_Z + ct, 2.5, 20.3, 8.5))
    return b.union(sh).union(cm).union(ln).union(hdr)


def m_esp32():
    z = TRAY_Z + TRAY_T + 3.0
    b = box(*ESP_C, z, ESP[0], ESP[1], 1.6)
    mod = box(ESP_C[0] + ESP[0] / 2 - 10.0, ESP_C[1], z + 1.6, 18.0, 25.5, 3.1)
    usb = box(ESP_C[0] - ESP[0] / 2 + 2.5, ESP_C[1], z + 1.6, 5.6, 7.6, 2.8)
    hdr = box(ESP_C[0], ESP_C[1] - ESP[1] / 2 + 1.5, z + 1.6, 48.3, 2.5, 8.5).union(
        box(ESP_C[0], ESP_C[1] + ESP[1] / 2 - 1.5, z + 1.6, 48.3, 2.5, 8.5))
    return b.union(mod).union(usb).union(hdr)


def m_buzzer():
    return disc(*BUZZ_C, TF + 0.4, BUZZ_D / 2 - 0.1, 8.5)


def m_leds():
    out = None
    for (x, y) in LED_POS:
        l = disc(x, y, TF + 5.6, 2.5, 5.0)
        out = l if out is None else out.union(l)
    return out


def m_usbc():
    b = box(0, T + 6.0, USB_Z - 5.4, 12.0, 12.0, 1.6)
    r = rrect(8.9, 3.2, 1.5, 0, 7.4, 0, 0).rotate((0, 0, 0), (1, 0, 0), -90).translate((0, T + 0.3, USB_Z))
    return b.union(r)


def save(shape, name, step=True):
    if step:
        cq.exporters.export(shape, os.path.join(OUT, name + ".step"))
    cq.exporters.export(shape, os.path.join(OUT, name + ".stl"), tolerance=0.03, angularTolerance=0.2)
    print("ok", name, flush=True)


PARTS = {
    "cuerpo_delta_frontal": lambda: front_parts()[0],
    "linea_naranja": lambda: front_parts()[2],
    "banda_tpu": band,
    "tapa_trasera_bisagra_panal": door,
    "difusor_bayoneta": diffuser,
    "aro_de_color": aro,
    "obturador_camara": shutter,
    "marco_tft": bezel,
    "bandeja_esp32": tray,
    "base_cuna_encajable": stand_cradle,
    "base_horquilla": stand_yoke,
    "perilla_izquierda": lambda: knob(-1),
    "perilla_derecha": lambda: knob(1),
    "placa_de_aula": name_plate,
    "guias_de_luz_x3": lambda: light_pipe(LED_POS[0]).union(light_pipe(LED_POS[1])).union(light_pipe(LED_POS[2])),
    "guia_luz_verde": lambda: light_pipe(LED_POS[0]),
    "guia_luz_amarilla": lambda: light_pipe(LED_POS[1]),
    "guia_luz_roja": lambda: light_pipe(LED_POS[2]),
}

MODS = {
    "mod_pn532": m_pn532,
    "mod_tft": m_tft,
    "mod_tft_pantalla": m_tft_screen,
    "mod_esp32cam": m_cam,
    "mod_esp32_devkit": m_esp32,
    "mod_buzzer": m_buzzer,
    "mod_leds": m_leds,
    "mod_usbc": m_usbc,
}

if __name__ == "__main__" and sys.argv[1:2] != ["none"]:
    which = sys.argv[1:] or list(PARTS) + list(MODS)
    for k in which:
        f = PARTS.get(k) or MODS.get(k)
        save(f(), k, step=True)
