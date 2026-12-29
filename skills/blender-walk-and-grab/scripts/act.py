"""Тест: человек подходит, берёт кружку, поворачивает голову, ставит кружку обратно.
blender -b --python act.py -- <rig.blend> <out.blend>"""
import bpy, sys, json, math, addon_utils, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion
SK = "~/.claude/skills/three-d-body-animation/scripts"
sys.path.insert(0, SK)
from gait_planner import Morph, plan
SRC, DST = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene; vl = bpy.context.view_layer; FPS = 24; END = 222
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, END
arm = next(o for o in bpy.data.objects if "control_rig_map" in o)
body = next(o for o in bpy.data.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers))
M = json.loads(arm["control_rig_map"]); FWD = Vector(arm["control_rig_forward"]).normalized(); UP = Vector((0, 0, 1)); LAT = UP.cross(FWD).normalized()
P = arm.pose.bones; B = arm.data.bones; AW = arm.matrix_world; AWi = AW.inverted(); GZ = arm.get("control_rig_ground", 0.0)
MX = "mixamorig:"

# ---------- мимика: целевые формы MPFB ----------
addon_utils.enable("bl_ext.user_default.mpfb", default_set=False)
from bl_ext.user_default.mpfb.services.targetservice import TargetService
import bl_ext.user_default.mpfb as mp
TD = os.path.join(os.path.dirname(mp.__file__), "data/targets/expression/units/caucasian")
FACE = {"blinkL": "eye-left-closure", "blinkR": "eye-right-closure", "smile": "mouth-corner-puller", "browL": "eyebrows-left-up", "browR": "eyebrows-right-up"}
SKEY = {}
for k, f in FACE.items():
    TargetService.load_target(body, os.path.join(TD, f + ".target.gz"), weight=0.0, name=k)
    SKEY[k] = body.data.shape_keys.key_blocks[k]

# ---------- помощники ----------
def RW(n): return AW @ B[n].matrix_local
def CW(n): return AW @ P[n].matrix
def upd(): arm.update_tag(); vl.update()
def setw(n, Mw): P[n].matrix = AWi @ Mw; upd()
def comp(v): return Vector((v.dot(LAT), v.dot(FWD), v.dot(UP)))
def vec(c): return LAT * c[0] + FWD * c[1] + UP * c[2]
def rot(axis, deg): return Matrix.Rotation(math.radians(deg), 4, axis)
def about(n, axis, deg):
    if abs(deg) < 1e-6: return
    Mw = CW(n); pv = Mw.translation
    setw(n, Matrix.Translation(pv) @ rot(axis, deg) @ Matrix.Translation(-pv) @ Mw)
def ss(x): x = min(1, max(0, x)); return x * x * x * (x * (6 * x - 15) + 10)
def track(keys, f):
    if f <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if f <= b: return va + (vb - va) * ss((f - a) / (b - a))
    return keys[-1][1]

# ---------- план походки и остановка ----------
ank = {s: RW(M[f"foot_{s}"]).translation for s in "lr"}
hip_half = abs((RW(M["thigh_l"]).translation - RW(M["thigh_r"]).translation).dot(LAT)) / 2
heel = comp(RW("MCH_heel_l").translation - ank["l"]); ball = comp(RW("MCH_ballpiv_l").translation - ank["l"])
L1 = (RW(M["calf_l"]).translation - RW(M["thigh_l"]).translation).length; L2 = (ank["l"] - RW(M["calf_l"]).translation).length
morph = Morph(L1 + L2, hip_half, ank["l"].z - GZ, (heel[1], heel[2]), (ball[1], ball[2]), hip_h=(RW(M["thigh_l"]).translation - ank["l"]).dot(UP))
p = plan("walk", morph, 110, FPS, {"start": 8, "step": 0.70, "lean": 1.5})
fw = {s: np.array([p["foot"][s]["ctrl"][i][1] for i in range(110)]) for s in "lr"}
planted = {s: np.abs(np.gradient(fw[s])) < 1e-4 for s in "lr"}
strikes = sorted((i, s) for s in "lr" for i in range(2, 100) if planted[s][i] and not planted[s][i - 1])
FS, SA = next((i, s) for i, s in strikes if i >= 40)          # на этом касании начинаем останавливаться
SB = "r" if SA == "l" else "l"
XA = float(fw[SA][FS + 3])
LB = next(i for i in range(FS - 4, FS + 12) if not planted[SB][i]); XB = float(fw[SB][LB - 1])   # отрыв задней стопы
LE = next(i for i in range(LB + 3, LB + 25) if planted[SB][i])
X2 = float(fw[SB][LE + 1])
print("ОСТАНОВКА касание", FS, SA, "отрыв задней", LB, "приставила", LE, "путь м", round(XA, 3))
bo = np.array([[p["body"]["offset"][i][k] for k in range(3)] for i in range(110)], float)
v0 = (bo[FS][1] - bo[FS - 1][1]); T = min(18, int(2.7 * (XA - bo[FS][1]) / v0))
def body_off(i):
    if i <= FS: return Vector(bo[i])
    u = min(1, (i - FS) / T); h = u * u * (3 - 2 * u)
    f = bo[FS][1] * (1 - h) + XA * h + v0 * T * (u ** 3 - 2 * u * u + u)
    w = ss((i - FS + 3) / 20); j = min(i, 109)
    return Vector((bo[j][0] * (1 - w) + REACH(i) * -0.012, f, bo[j][2] * (1 - w) - 0.010 * w))
def foot(s, i):
    F = p["foot"][s]; j = min(i, 109)
    if s == SA:
        if i <= FS + 5: return Vector(F["ctrl"][j]), F["pitch"][j], F["roll"][j], F["toe"][j]
        c = F["ctrl"][FS + 5]; return Vector((c[0] if abs(c[0]) < 1 else 0, XA, 0)), 0.0, 0.0, 0.0
    if i < LB: return Vector(F["ctrl"][j]), F["pitch"][j], F["roll"][j], F["toe"][j]
    if i < LE:
        c = Vector(F["ctrl"][j]); s0 = float(fw[SB][LB + 1]); c.y = c.y if i <= LB + 1 else s0 + (c.y - s0) * (XA - s0) / (X2 - s0)
        pt = F["pitch"][j]; return Vector((c.x, c.y, c.z)), (pt if pt > 0 else pt * 0.15), F["roll"][j], F["toe"][j]
    c = F["ctrl"][LE + 1]; return Vector((c[0], XA, 0)), 0.0, 0.0, 0.0

# ---------- события (кадры) ----------
R0, G, LIFT, UPF, DOWN, REL = 58, 82, 88, 110, 152, 172
def REACH(i): return track([(R0, 0), (G, 1), (LIFT, 1), (UPF, .25), (DOWN, .25), (REL - 4, 1), (REL + 6, 1), (208, 0)], i)
EYE_YAW = [(108, 0), (112, -16), (122, -5), (136, -5), (140, 8), (148, 0)]
HEAD_YAW = [(60, 0), (78, -9), (108, -6), (113, -6), (126, -42), (138, -42), (151, -9), (178, -9), (192, 0)]
HEAD_PIT = [(30, 0), (52, 14), (62, 17), (86, 20), (108, 4), (124, -2), (137, -2), (152, 18), (174, 20), (196, 2)]
CHEST_YAW = [(R0, 0), (G, 7), (LIFT, 7), (UPF, 1), (117, 1), (130, -7), (139, -7), (154, 6), (REL, 7), (198, 0)]
SMILE = [(116, 0), (128, .75), (140, .7), (156, .15), (204, .1)]
BROW = [(111, 0), (117, .8), (132, .25), (146, 0)]
BLINKS = [26, 57, 114, 139, 180]

# ---------- кружка и стойка ----------
base = Vector((0, 0, GZ)) + FWD * 0
TOP = GZ + 0.93; R, H = 0.040, 0.112
MUG0 = base + FWD * (XA + 0.335) + LAT * -0.185 + UP * (TOP - GZ + H / 2)
def mat(name, col, rough, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    for k, v in kw.items(): b.inputs[k].default_value = v
    return m
bpy.ops.mesh.primitive_cylinder_add(radius=R, depth=H, vertices=64, location=(0, 0, 0)); mug = bpy.context.object; mug.name = "MUG"
bpy.ops.mesh.primitive_torus_add(major_radius=0.024, minor_radius=0.0055, major_segments=40, location=(R + 0.010, 0, 0), rotation=(math.pi / 2, 0, 0)); hd = bpy.context.object
for o in (mug, hd): o.select_set(True)
vl.objects.active = mug; bpy.ops.object.join(); bpy.ops.object.shade_auto_smooth(angle=0.7)
mug.data.materials.clear(); mug.data.materials.append(mat("mug", (.62, .12, .07), .28))
yaw = math.atan2((LAT * 1.0 + FWD * .25).y, (LAT * 1.0 + FWD * .25).x)
MUGM = Matrix.Translation(MUG0) @ Matrix.Rotation(yaw, 4, 'Z')
mug.rotation_mode = 'QUATERNION'; mug.matrix_world = MUGM
def box(name, lat, fwd, z0, z1, wl, wf, m):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name
    o.matrix_world = Matrix.Translation(base + LAT * lat + FWD * fwd + UP * ((z0 + z1) / 2)) @ Matrix([LAT, FWD, UP]).transposed().to_4x4() @ Matrix.Diagonal((wl, wf, z1 - z0, 1))
    bv = o.modifiers.new("b", "BEVEL"); bv.width = .006; bv.segments = 3; o.data.materials.append(m); return o
wood = mat("wood", (.30, .16, .08), .5); paint = mat("paint", (.10, .17, .19), .6)
box("top", -.05, XA + .24 + .25, TOP - GZ - .04, TOP - GZ, 1.5, .5, wood); box("front", -.05, XA + .24 + .30, 0, TOP - GZ - .04, 1.4, .36, paint)

# ---------- кисть: опорные оси ----------
hb = M["hand_r"]; HB0 = RW(hb); W0 = HB0.translation
kn = {n: RW(MX + f"RightHand{n}1").translation for n in ("Index", "Middle", "Ring", "Pinky")}
d0 = (kn["Middle"] - W0).normalized(); u0 = kn["Index"] - kn["Pinky"]; u0 = (u0 - d0 * u0.dot(d0)).normalized(); n0 = u0.cross(d0).normalized()
rest3 = Matrix([d0, u0, n0]).transposed()
def hand_rot(F, U):
    F = F.normalized(); U = (U - F * U.dot(F)).normalized(); return Matrix([F, U, U.cross(F)]).transposed() @ rest3.transposed()
F_G = (FWD * 1.0 + LAT * .30); U_G = UP
RG = hand_rot(F_G, U_G)                                   # поворот кисти в захвате (мир)
kc = (kn["Middle"] + kn["Ring"]) / 2 - W0
PALM = 0.014
nG = (RG @ n0); GC = RG @ (kc + d0 * 0.012) + nG * (R + PALM)  # центр кружки относительно запястья
def wrist_for(mugpos, back=0.0, up=0.0): return mugpos - GC - nG * back + UP * up
CT = "CTRL_IK_hand_r"; CT0 = RW(CT)
EP = "CTRL_elbow_r"; EP0 = RW(EP).to_3x3().to_4x4()
def set_elbow():                                          # локоть вниз и назад у корпуса, а не в сторону
    sh = CW(M["upperarm_r"]).translation; o = CW(M["upperarm_l"]).translation; out = (sh - o); out = (out - UP * out.dot(UP)).normalized()
    setw(EP, Matrix.Translation(sh - UP * .60 - FWD * .28 + out * .10) @ EP0)
def set_hand(w, R3): set_elbow(); setw(CT, Matrix.Translation(w) @ R3.to_4x4() @ (CT0.to_3x3().to_4x4()))

FING = [f"RightHand{n}{k}" for n in ("Index", "Middle", "Ring", "Pinky", "Thumb") for k in (1, 2, 3)]
def reset():
    for b in P:
        if b.name.startswith("MCH_") or "IK" in b.constraints: continue
        b.location = (0, 0, 0); b.scale = (1, 1, 1)
        if b.rotation_mode == "QUATERNION": b.rotation_quaternion = (1, 0, 0, 0)
        else: b.rotation_euler = (0, 0, 0)
    for s in "lr": P[f"CTRL_foot_{s}"]["roll"] = 0.0
    P["CTRL_root"]["arm_ik_l"] = 0.0; P["CTRL_root"]["arm_ik_r"] = 0.0; upd()
for n in FING:
    for q in (n, n.replace("Right", "Left")): P[MX + q].rotation_mode = "QUATERNION"
def bend0(s):                                            # локоть уже согнут в исходной позе: вычитаем
    a, b_, c_ = (RW(M[f"{k}_{s}"]).translation for k in ("upperarm", "lowerarm", "hand")); return math.degrees((b_ - a).angle(c_ - b_))
EL0 = {s: bend0(s) for s in "lr"}; print("ЛОКОТЬ в исходной позе", EL0)
body.hide_viewport = True; reset(); sgn = {}
for s in "lr":
    lo = P[f"CTRL_FK_lowerarm_{s}"]; lo.rotation_mode = "XYZ"
    d = (CW(M[f"hand_{s}"]).translation - CW(M[f"lowerarm_{s}"]).translation).normalized(); q = d.rotation_difference(-UP); about(f"CTRL_FK_upperarm_{s}", q.axis, math.degrees(q.angle))
    lo.rotation_euler = (0.4, 0, 0); upd(); sgn[s] = 1.0 if (CW(M[f"hand_{s}"]).translation - CW(M[f"lowerarm_{s}"]).translation).dot(FWD) > 0 else -1.0
    reset()

ABD = 5.0
def pose_body(i):
    reset(); j = min(i, 109); b = p["body"]; w = ss((i - FS + 3) / 18); k = 1 - w; rch = REACH(i)
    T0 = RW("CTRL_torso"); cy = track(CHEST_YAW, i); br = math.sin(i / FPS * 2 * math.pi / 3.6)
    Rb = rot(UP, b["yaw"][j] * k + cy * .3) @ rot(FWD, -b["roll"][j] * k) @ rot(LAT, b["lean"][j] * k + 1.0 * w + rch * 5.0)
    setw("CTRL_torso", Matrix.Translation(T0.translation + vec(body_off(i))) @ Rb @ Matrix.Translation(-T0.translation) @ T0)
    for n in M["spine"]: about(n, UP, (-0.6 * b["yaw"][j] * k + cy * .7) / 3)
    about(M["spine"][-1], LAT, -0.7 * br * w)
    h = p["head"]; hy = track(HEAD_YAW, i) - cy * .8; hp = track(HEAD_PIT, i) - rch * 3.0; hyn = track(HEAD_YAW, i - 2) - cy * .8
    about(M["neck"], UP, hyn * .38 + h["yaw"][j] * k * .4); about(M["neck"], LAT, hp * .35)
    about(M["head"], UP, hy * .62 + h["yaw"][j] * k * .6); about(M["head"], LAT, hp * .65 + h["pitch"][j] * k); about(M["head"], FWD, -h["roll"][j] * k + track(HEAD_YAW, i) * .07)
    ey = track(EYE_YAW, i); ep = track([(30, 0), (44, 12), (90, 14), (108, 2), (138, 0), (143, 14), (176, 12), (194, 0)], i)
    for e in ("LeftEye", "RightEye"): about(MX + e, UP, ey); about(MX + e, LAT, ep)
    for s in "lr":
        c, pt, rl, toe = foot(s, i); R_ = RW(f"CTRL_foot_{s}")
        setw(f"CTRL_foot_{s}", Matrix.Translation(R_.translation + vec(c)) @ rot(LAT, pt) @ Matrix.Translation(-R_.translation) @ R_)
        P[f"CTRL_foot_{s}"]["roll"] = float(rl); upd()
        if M.get(f"toe_{s}") and abs(toe) > 1e-6: about(f"CTRL_toe_{s}", LAT, float(toe))
    chest = CW(M["spine"][-1]).to_3x3() @ RW(M["spine"][-1]).to_3x3().inverted()
    for s, side in (("l", 1), ("r", -1)):
        A = p["arm"][s]; sw = A["swing"][j] * k + 4 * w; bd = A["bend"][j] * k + 16 * w
        down = chest @ (rot(FWD, side * ABD).to_3x3() @ -UP); target = rot(chest @ LAT, -sw).to_3x3() @ down
        cur = (CW(M[f"lowerarm_{s}"]).translation - CW(M[f"upperarm_{s}"]).translation).normalized(); q = cur.rotation_difference(target.normalized())
        about(f"CTRL_FK_upperarm_{s}", q.axis, math.degrees(q.angle)); P[f"CTRL_FK_lowerarm_{s}"].rotation_euler = (sgn[s] * math.radians(bd - EL0[s]), 0, 0)
    upd()

# ---------- решатель захвата: сгибаем каждую фалангу до касания ----------
pose_body(G); P["CTRL_root"]["arm_ik_r"] = 1.0; set_hand(wrist_for(MUG0), RG); upd()
print("ЗАПЯСТЬЕ недолёт мм", round((CW(hb).translation - wrist_for(MUG0)).length * 1000, 2))
gi = {g.index: g.name for g in body.vertex_groups}; own = {n: [] for n in FING}
for v in body.data.vertices:
    bg = [g for g in v.groups if gi[g.group].startswith(MX)]
    if bg and any(gi[g.group] == "body" for g in v.groups):
        nm = gi[max(bg, key=lambda g: g.weight).group].replace(MX, "")
        if nm in own: own[nm].append(v.index)
print("ТОЧЕК", {k[9:]: len(v) for k, v in own.items()})
body.hide_viewport = False
def clear(n):
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.data; mw = body.matrix_world
    pts = np.array([mw @ EV[i] for i in own[n]]) if False else None
    co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    q = co[np.array(own[n])] - np.array(AWloc(MUG0)); inz = np.abs(q[:, 2]) < H / 2 + .004
    return float((np.hypot(q[:, 0], q[:, 1])[inz]).min() - R) if inz.any() else 1.0
def AWloc(v): return body.matrix_world.inverted() @ v
for m in body.modifiers:
    if m.type == 'MASK': m.show_viewport = False
# ---------- пальцы: поза задаётся естественными углами суставов (плюс = к ладони) ----------
FN = ("Index", "Middle", "Ring", "Pinky"); AXR = d0.cross(n0).normalized()
def rpos(fn, k): return RW(MX + f"RightHand{fn}{k}").translation if k < 4 else AW @ B[MX + f"RightHand{fn}3"].tail_local
def rdir(fn, k): return (rpos(fn, k + 1) - rpos(fn, k)).normalized() if k else (rpos(fn, 1) - W0).normalized()
def sang(a_, b_):
    a_, b_ = (a_ - AXR * a_.dot(AXR)).normalized(), (b_ - AXR * b_.dot(AXR)).normalized(); return math.degrees(math.atan2(a_.cross(b_).dot(AXR), a_.dot(b_)))
def flat(v): return (v - n0 * v.dot(n0)).normalized()
REST = {fn: [sang(rdir(fn, k - 1), rdir(fn, k)) for k in (1, 2, 3)] for fn in FN}
def lax(n, w): return (RW(MX + n).to_3x3().inverted() @ w).normalized()
LAX = {fn: [lax(f"RightHand{fn}{k}", AXR - rdir(fn, k) * AXR.dot(rdir(fn, k))) for k in (1, 2, 3)] for fn in FN}
SPR = {fn: math.atan2(flat(rdir(fn, 1)).cross(flat(rdir("Middle", 1))).dot(n0), flat(rdir(fn, 1)).dot(flat(rdir("Middle", 1)))) for fn in FN}
def fq(fn, k, a, spread):
    q = Quaternion(LAX[fn][k - 1], math.radians(a - REST[fn][k - 1]))
    return Quaternion(lax(f"RightHand{fn}1", n0), SPR[fn] * spread) @ q if k == 1 else q
def fpose(fn, A, spread): return {f"RightHand{fn}{k}": fq(fn, k, A[k - 1], spread) for k in (1, 2, 3)}
def fset(fn, A, spread):
    for n, q in fpose(fn, A, spread).items(): P[MX + n].rotation_quaternion = q
    upd()
print("УГЛЫ ПОКОЯ", {f: [round(x) for x in v] for f, v in REST.items()})
A_RELAX = {"Index": (22, 28, 14), "Middle": (30, 34, 18), "Ring": (34, 38, 20), "Pinky": (36, 38, 20)}
A_OPEN = {"Index": (6, 18, 9), "Middle": (8, 20, 10), "Ring": (10, 22, 11), "Pinky": (10, 24, 12)}
SPG, SPO, SPR_ = .6, .35, .8                              # сведение пальцев: захват, раскрытая, покой
own["PALM"] = [v.index for v in body.data.vertices if (lambda b: b and any(gi[g.group] == "body" for g in v.groups) and gi[max(b, key=lambda g: g.weight).group] == MX + "RightHand")([g for g in v.groups if gi[g.group].startswith(MX)])]
AHEAD = .024                                              # центр кружки впереди костяшек: пальцы обнимают, а не цепляются кончиками
def place(): 
    global GC; GC = RG @ (kc + d0 * AHEAD) + nG * (R + PALM); set_hand(wrist_for(MUG0), RG); upd()
NNS = {fn: [f"RightHand{fn}{k}" for k in (1, 2, 3)] for fn in FN}
def ok_(fn, m, p_): fset(fn, (m, p_, p_ * .65), SPG); return min(clear(n) for n in NNS[fn])
def seat(ah):
    global AHEAD, PALM
    AHEAD, PALM, worst = ah, .008, -1
    for fn in FN: fset(fn, (6, 14, 9), SPG)
    place()
    while PALM < .045:
        worst = min([clear("PALM")] + [clear(f"RightHand{n}1") for n in FN])
        if worst >= .0004: break
        PALM += max(.0006, min(.004, -worst * .6)); place()
def solve(fn, ms, it):
    best = None
    for m in ms:
        lo_, hi_ = 12.0, 75.0
        if ok_(fn, m, lo_) < .0006: continue
        for _ in range(it):
            mid = (lo_ + hi_) / 2
            if ok_(fn, m, mid) >= .0006: lo_ = mid
            else: hi_ = mid
        g = ok_(fn, m, lo_) * 1000; cost = abs(lo_ - 38) + .6 * abs(m - 24) + 6 * max(0, g - 1)
        if best is None or cost < best[0]: best = (cost, m, lo_, g)
    return best or (200, 0, 12, 99)
tab = []
for ah in (-.012, 0, .012, .024, .036):
    seat(ah); s_ = [solve(fn, range(0, 41, 10), 5) for fn in FN]; tab.append((sum(x[0] for x in s_), ah, PALM)); print("ПОСАДКА", ah, "ладонь", round(PALM * 1000, 1), [(round(x[1]), round(x[2]), round(x[3], 1)) for x in s_], round(tab[-1][0]))
seat(min(tab)[1]); print("ВЫБРАНО", AHEAD, round(PALM * 1000, 1))
CLOSED, OPEN, RELAX = {}, {}, {}
for fn in FN:
    _, m, p_, g = solve(fn, range(0, 45, 3), 8); fset(fn, (m, p_, p_ * .65), SPG); print("ЗАХВАТ", fn, [round(m), round(p_), round(p_ * .65)], "зазор мм", round(g, 2))
    CLOSED.update(fpose(fn, (m, p_, p_ * .65), SPG)); OPEN.update(fpose(fn, A_OPEN[fn], SPO)); RELAX.update(fpose(fn, A_RELAX[fn], SPR_))
# большой палец: встаёт на ближнюю сторону кружки, назад не гнётся
TN = ["RightHandThumb1", "RightHandThumb2", "RightHandThumb3"]; n = MX + TN[0]
cur = (CW(MX + TN[1]).translation - CW(n).translation).normalized(); want = (nG * .93 + (RG @ d0) * .10 - UP * .30).normalized()
q = cur.rotation_difference(want); about(n, q.axis, math.degrees(q.angle)); Q0 = [P[MX + x].rotation_quaternion.copy() for x in TN]
AX = [(CW(MX + x).to_3x3().inverted() @ -UP).normalized() for x in TN]; ANG = [0.0, 0.0, 0.0]
def put(k, a): ANG[k] = a; P[MX + TN[k]].rotation_quaternion = Q0[k] @ Quaternion(AX[k], math.radians(a)); upd()
for k, (lo_, hi_) in enumerate([(-30, 35), (-4, 40), (0, 45)]):
    put(k, lo_); a = lo_
    for st in (6, 2, .5):
        while a + st <= hi_:
            put(k, a + st)
            if min(clear(x) for x in TN[k:]) < .0006: break
            a += st
    put(k, a if a + .5 <= hi_ or k == 0 else 12)
for k, x in enumerate(TN):
    CLOSED[x] = P[MX + x].rotation_quaternion.copy(); OPEN[x] = Q0[k] @ Quaternion(AX[k], math.radians(ANG[k] + (-26, -2, 0)[k])); print("ПАЛЕЦ", x, round(ANG[k], 1), "зазор мм", round(clear(x) * 1000, 2))
td = (RW(MX + TN[1]).translation - RW(MX + TN[0]).translation).normalized(); tq = Quaternion().slerp(td.rotation_difference((d0 * .9 + n0 * .45).normalized()), .55); Rt = RW(MX + TN[0]).to_quaternion()
RELAX[TN[0]] = Rt.inverted() @ tq @ Rt
for k in (1, 2): RELAX[TN[k]] = Quaternion(lax(TN[k], AXR), math.radians((8, 12)[k - 1]))
body.hide_viewport = True
def fingers(i):
    for n in FING:
        o = {"Index": 0, "Middle": 1, "Ring": 1, "Pinky": 2, "Thumb": 0}[n[9:-1]]
        op = track([(R0 + 2, 0), (G - 9, 1), (REL + 9, 1), (REL + 23, 0)], i); c = track([(G - 3 + o * .5, 0), (G + 2 + o * .5, 1), (REL, 1), (REL + 6 + o * .5, 0)], i)
        P[MX + n].rotation_quaternion = RELAX[n].slerp(OPEN[n], op).slerp(CLOSED[n], c)
        l = P[MX + n.replace("Right", "Left")]; q = RELAX[n]; l.rotation_quaternion = Quaternion((q.w, q.x, -q.y, -q.z))   # левая рука расслаблена

# ---------- руки не проходят сквозь тело: отводим плечо, пока зазор не станет 10 мм ----------
from mathutils.bvhtree import BVHTree
dom = {}
for v in body.data.vertices:
    bg = [g for g in v.groups if gi[g.group].startswith(MX)]
    if bg and any(gi[g.group] == "body" for g in v.groups): dom[v.index] = gi[max(bg, key=lambda g: g.weight).group].replace(MX, "")
TOR = [tuple(q.vertices) for q in body.data.polygons if all(dom.get(k, "Arm").startswith(("Hips", "Spine", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg")) for k in q.vertices)]
from collections import Counter
_ec = Counter(tuple(sorted((q[i], q[(i + 1) % len(q)]))) for q in TOR for i in range(len(q))); _rim = {k for e, c_ in _ec.items() if c_ == 1 for k in e}
for _ in range(2): _rim |= {k for q in TOR if any(x in _rim for x in q) for k in q}
RIM = {i for i, q in enumerate(TOR) if any(k in _rim for k in q)}      # край выреза у плеча и шеи: там знак расстояния врёт
ARMV = {S: [k for k, n in dom.items() if n.startswith((S + "ForeArm", S + "Hand"))][::3] for S in ("Left", "Right")}
def gap(S):
    me = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; co = [v.co for v in me.vertices]; bv = BVHTree.FromPolygons(co, TOR); lo = 1.0
    for k in ARMV[S]:
        h = bv.find_nearest(co[k], .06)
        if h[0] is not None and h[2] not in RIM: lo = min(lo, math.copysign(h[3], (co[k] - h[0]).dot(h[1])))
    return lo * body.matrix_world.to_scale()[0]
while ABD < 24:
    body.hide_viewport = True; g_ = []
    for i in list(range(1, 60, 5)) + [100, 215]:
        pose_body(i); fingers(i); body.hide_viewport = False; upd(); g_.append(min(gap(S) for S in ("Left", "Right"))); body.hide_viewport = True
    print("ОТВОД РУК", ABD, "° зазор мм", round(min(g_) * 1000, 1))
    if min(g_) >= .010: break
    ABD += 2
# ---------- путь руки ----------
pose_body(R0); hang_w = CW(hb).translation.copy(); hang_r = (CW(hb).to_3x3() @ HB0.to_3x3().inverted())
pose_body(212); hang2_w = CW(hb).translation.copy(); hang2_r = (CW(hb).to_3x3() @ HB0.to_3x3().inverted())
MUGUP = MUG0 + UP * .215 - FWD * .07 + LAT * .075
RT = hand_rot(FWD * 1 + LAT * .1 + UP * .35, UP * 1 - FWD * .3)
RB = hang2_r.to_quaternion().slerp(RG.to_quaternion(), .45).to_matrix()
KEYS = [(R0, hang_w, hang_r), (R0 + 8, hang_w + UP * .17 - FWD * .05 - LAT * .01, RT), (G - 8, wrist_for(MUG0, .080, .025) - FWD * .045, RG), (G - 3, wrist_for(MUG0, .012, .002), RG), (G, wrist_for(MUG0), RG), (LIFT, wrist_for(MUG0), RG),
        (UPF, wrist_for(MUGUP), RG), (DOWN, wrist_for(MUGUP), RG), (REL - 6, wrist_for(MUG0, 0, .012), RG), (REL - 2, wrist_for(MUG0), RG), (REL + 4, wrist_for(MUG0), RG),
        (REL + 13, wrist_for(MUG0, .080, .025) - FWD * .03, RG), (REL + 25, hang2_w + UP * .16 - LAT * .01 - FWD * .05, RB), (214, hang2_w, hang2_r)]
def hand_at(i):
    if i <= KEYS[0][0]: return KEYS[0][1], KEYS[0][2]
    for n, (a, b) in enumerate(zip(KEYS, KEYS[1:])):
        if i <= b[0]:
            t = (i - a[0]) / (b[0] - a[0]); dt = b[0] - a[0]
            def tan(k):
                if k in (0, len(KEYS) - 1): return Vector((0, 0, 0))
                l, c, r = KEYS[k - 1], KEYS[k], KEYS[k + 1]
                if (l[1] - c[1]).length < 1e-5 or (r[1] - c[1]).length < 1e-5: return Vector((0, 0, 0))
                return (r[1] - l[1]) / (r[0] - l[0]) * .8
            m0, m1 = tan(n) * dt, tan(n + 1) * dt; t2, t3 = t * t, t * t * t
            w = a[1] * (2 * t3 - 3 * t2 + 1) + m0 * (t3 - 2 * t2 + t) + b[1] * (-2 * t3 + 3 * t2) + m1 * (t3 - t2)
            return w, a[2].to_quaternion().slerp(b[2].to_quaternion(), ss(t)).to_matrix()
    return KEYS[-1][1], KEYS[-1][2]

# ---------- ключи ----------
prevq = {}
for i in range(1, END + 1):
    pose_body(i)
    ik = track([(R0 - 4, 0), (R0 + 5, 1), (214, 1), (217, 1)], i)
    if ik > 0:
        fkw = CW(hb).copy(); w, r3 = hand_at(i)
        if i <= R0: w, r3 = fkw.translation, fkw.to_3x3() @ HB0.to_3x3().inverted()
        P["CTRL_root"]["arm_ik_r"] = ik; set_hand(w, r3)
    fingers(i); upd()
    for bb in P:
        if bb.name.startswith("MCH_") or "IK" in bb.constraints or bb.name.endswith("_out"): continue
        if bb.rotation_mode == "QUATERNION":
            qq = bb.rotation_quaternion.copy()
            if bb.name in prevq and prevq[bb.name].dot(qq) < 0: qq.negate(); bb.rotation_quaternion = qq
            prevq[bb.name] = qq.copy(); bb.keyframe_insert("rotation_quaternion", frame=i)
        else: bb.keyframe_insert("rotation_euler", frame=i)
        bb.keyframe_insert("location", frame=i)
    for s in "lr": P[f"CTRL_foot_{s}"].keyframe_insert('["roll"]', frame=i)
    P["CTRL_root"].keyframe_insert('["arm_ik_r"]', frame=i)
    bl = max([max(0, 1 - abs(i - c) / 2.6) for c in BLINKS]); sm = track(SMILE, i); bw = track(BROW, i)
    for k, v in (("blinkL", bl), ("blinkR", bl), ("smile", sm), ("browL", bw), ("browR", bw)): SKEY[k].value = v; SKEY[k].keyframe_insert("value", frame=i)

# ---------- кружка в руке: Child Of, вес 0 -> 1 -> 0 ступенькой ----------
c = mug.constraints.new("CHILD_OF"); c.target = arm; c.subtarget = hb
sc.frame_set(G); c.inverse_matrix = (AW @ arm.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones[hb].matrix).inverted()
def key_mug(f, inf):
    for d in ("location", "rotation_quaternion"): mug.keyframe_insert(d, frame=f)
    c.influence = inf; c.keyframe_insert("influence", frame=f)
key_mug(1, 0); key_mug(G - 1, 0); key_mug(G, 1); key_mug(REL - 1, 1)
sc.frame_set(REL); c.influence = 1; vl.update(); held = mug.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy()
c.influence = 0; mug.matrix_world = held; key_mug(REL, 0)
act = mug.animation_data.action
for fc in act.layers[0].strips[0].channelbag(mug.animation_data.action_slot).fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
json.dump({"FS": FS, "LE": LE, "G": G, "REL": REL, "R": R, "H": H, "MUG0": list(MUG0), "XA": XA, "fwd": list(FWD), "lat": list(LAT), "GZ": GZ, "top": TOP}, open(os.path.join(os.path.dirname(DST), "act.json"), "w"))
body.hide_viewport = False
for m in body.modifiers:
    if m.type == 'MASK': m.show_viewport = True
sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=DST); print("СОХРАНЕНО", DST)
