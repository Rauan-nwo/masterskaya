"""Числовая проверка: кружка в руке, скачки, пальцы сквозь кружку, стопы, длина и локоть."""
import bpy, sys, json, os, math
import numpy as np
from mathutils import Vector
SRC = sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=SRC); sc = bpy.context.scene; d = json.load(open(os.path.join(os.path.dirname(SRC), "act.json")))
arm = next(o for o in bpy.data.objects if "control_rig_map" in o); body = next(o for o in bpy.data.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)); mug = bpy.data.objects["MUG"]
for m in body.modifiers:
    if m.type in ('MASK', 'SUBSURF'): m.show_viewport = False
gi = {g.index: g.name for g in body.vertex_groups}; own = {"hand": [], "l": [], "r": []}
for v in body.data.vertices:
    n = {gi[g.group]: g.weight for g in v.groups}
    if "body" not in n: continue
    b = max((k for k in n if k.startswith("mixamorig")), key=lambda k: n[k], default="")
    if "RightHand" in b: own["hand"].append(v.index)
    for s, S_ in (("l", "Left"), ("r", "Right")):
        if b.endswith(S_ + "Foot") or b.endswith(S_ + "ToeBase"): own[s].append(v.index)
G, REL, R, H, GZ = d["G"], d["REL"], d["R"], d["H"], d["GZ"]
mp, loc, pen, feet, elb, wr, low, tab = {}, {}, {}, {"l": {}, "r": {}}, {}, {}, {}, {}
for f in range(1, sc.frame_end + 1):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); mw = mug.evaluated_get(dg).matrix_world.copy(); P = arm.evaluated_get(dg).pose.bones
    hb = arm.matrix_world @ P["mixamorig:RightHand"].matrix; mp[f] = mw.translation.copy(); loc[f] = hb.inverted() @ mw.translation; wr[f] = hb.translation.copy()
    a, b, c = (P["mixamorig:Right" + k].matrix.translation for k in ("Arm", "ForeArm", "Hand")); elb[f] = 180 - math.degrees((b - a).angle(c - b))
    me = body.evaluated_get(dg).data; co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); W = np.array(body.matrix_world); co = co @ W[:3, :3].T + W[:3, 3]
    if 62 <= f <= 190:
        q = (np.c_[co[own["hand"]], np.ones(len(own["hand"]))] @ np.array(mw.inverted()).T)[:, :3]; z = np.abs(q[:, 2]) < H / 2; pen[f] = float((np.hypot(q[:, 0], q[:, 1])[z]).min() - R) * 1000 if z.any() else 99
    for s in "lr": feet[s][f] = co[own[s]]
    low[f] = min(float(co[own[s]][:, 2].min()) for s in "lr") - GZ
    h = co[own["hand"]]; fd = h @ np.array(d["fwd"]) - (d["XA"] + .24); dz = d["top"] - h[:, 2]; ins = (fd > 0) & (dz > 0) & (dz < .04); tab[f] = float(np.minimum(fd, dz)[ins].max() * 1000) if ins.any() else 0
print("ПРОВЕРКА скачок при взятии мм", round((mp[G] - mp[G - 1]).length * 1000, 3), "| при постановке мм", round((mp[REL] - mp[REL - 1]).length * 1000, 3))
print("ПРОВЕРКА скольжение кружки в кисти мм", round(max((loc[f] - loc[G]).length for f in range(G, REL)) * 1000, 3), "| кружка после отпускания мм", round(max((mp[f] - mp[REL]).length for f in range(REL, sc.frame_end + 1)) * 1000, 3), "| ошибка места мм", round((mp[REL] - Vector(d["MUG0"])).length * 1000, 2))
bad = {f: round(v, 1) for f, v in pen.items() if v < -.5}; print("ПРОВЕРКА пальцы сквозь кружку: худшее мм", round(min(pen.values()), 2), "кадров", len(bad), dict(list(bad.items())[:14]))
for s in "lr":
    lo = {f: float(feet[s][f][:, 2].min() - GZ) * 1000 for f in feet[s]}; sl = []
    for f in range(2, sc.frame_end + 1):
        t = (feet[s][f][:, 2] - GZ < .006) & (feet[s][f - 1][:, 2] - GZ < .006)
        if t.sum() > 3: sl.append((float(np.median(np.hypot(*(feet[s][f][t] - feet[s][f - 1][t])[:, :2].T))) * 1000, f))
    print("ПРОВЕРКА стопа", s, "ниже пола мм", round(min(lo.values()), 1), "| выше пола стоя мм", round(max(lo[f] for f in range(70, 200)), 1), "| скольжение худшее мм/кадр", [(round(a, 1), f) for a, f in sorted(sl, reverse=True)[:4]])
sp = [(wr[f + 1] - wr[f]).length for f in range(60, sc.frame_end)]; ac = [abs(b - a) * 1000 for a, b in zip(sp, sp[1:])]; print("ПРОВЕРКА локоть мин/макс", round(min(elb.values())), round(max(elb.values())), "| рывок кисти худший мм/кадр²", round(max(ac), 1), "кадр", 61 + ac.index(max(ac)))

print("ПРОВЕРКА кисть в столешнице, мм:", {f: round(v, 1) for f, v in tab.items() if v > .5})
print("ПРОВЕРКА обе стопы в воздухе, кадры:", {f: round(v * 1000, 1) for f, v in low.items() if v > .004})

# ---------- СУСТАВЫ: пальцы не гнутся назад, кончик не согнут сильнее середины, кисть не вывернута ----------
B = arm.data.bones; X = "mixamorig:"; bad = {}; ext = {}; wrist = {}
for S in ("Right", "Left"):
    g = lambda n: B[X + S + "Hand" + n].head_local
    d0 = (g("Middle1") - g("")).normalized(); u = g("Index1") - g("Pinky1"); u = (u - d0 * u.dot(d0)).normalized(); n0 = u.cross(d0).normalized() * (1 if S == "Right" else -1); A0 = d0.cross(n0).normalized()
    for f in range(1, sc.frame_end + 1, 2):
        sc.frame_set(f); P = arm.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones
        rel = lambda n: P[X + S + n].matrix.to_3x3() @ B[X + S + n].matrix_local.to_3x3().inverted()
        ax = rel("Hand") @ A0; wrist[S, f] = math.degrees((rel("ForeArm").inverted() @ rel("Hand")).to_quaternion().angle)
        for fn in ("Index", "Middle", "Ring", "Pinky"):
            a = [P[X + S + "Hand"].head] + [P[X + S + f"Hand{fn}{k}"].head for k in (1, 2, 3)] + [P[X + S + f"Hand{fn}3"].tail]; ds = [q - p for p, q in zip(a, a[1:])]; r = []
            for p, q in zip(ds, ds[1:]):
                p = (p - ax * p.dot(ax)).normalized(); q = (q - ax * q.dot(ax)).normalized(); r.append(math.degrees(math.atan2(p.cross(q).dot(ax), p.dot(q))))
            for k, (v, lo, hi) in enumerate(zip(r, (-5, 0, -3), (90, 105, 70))):
                e = ext.setdefault((fn, k), [v, v]); e[0] = min(e[0], v); e[1] = max(e[1], v)
                if v < lo or v > hi: bad.setdefault(f"{S} {fn} {('MCP', 'PIP', 'DIP')[k]}", []).append((f, round(v)))
            if r[2] > r[1] + 15: bad.setdefault(f"{S} {fn} крючок", []).append((f, round(r[2] - r[1])))
print("ПРОВЕРКА суставы пальцев, нарушения:", {k: (len(v), v[:2]) for k, v in bad.items()})
print("ПРОВЕРКА углы пальцев мин/макс:", {fn: [tuple(round(x) for x in ext[fn, k]) for k in range(3)] for fn in ("Index", "Middle", "Ring", "Pinky")})
w = max(wrist, key=wrist.get); print("ПРОВЕРКА поворот кисти к предплечью макс", round(wrist[w]), "°", w)

# ---------- РУКА В ТЕЛЕ: предплечье и кисть против туловища и ног ----------
from mathutils.bvhtree import BVHTree
dom = {}
for v in body.data.vertices:
    n = {gi[g.group]: g.weight for g in v.groups}
    if "body" in n and any(k.startswith(X) for k in n): dom[v.index] = max((k for k in n if k.startswith(X)), key=lambda k: n[k]).replace(X, "")
TOR = [tuple(q.vertices) for q in body.data.polygons if all(dom.get(k, "Arm").startswith(("Hips", "Spine", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg")) for k in q.vertices)]
from collections import Counter
_ec = Counter(tuple(sorted((q[i], q[(i + 1) % len(q)]))) for q in TOR for i in range(len(q))); _rim = {k for e, c_ in _ec.items() if c_ == 1 for k in e}
for _ in range(2): _rim |= {k for q in TOR if any(x in _rim for x in q) for k in q}
RIM = {i for i, q in enumerate(TOR) if any(k in _rim for k in q)}      # край выреза у плеча и шеи: там знак расстояния врёт
gp = {}
for f in range(1, sc.frame_end + 1, 3):
    sc.frame_set(f); me = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; co = [v.co for v in me.vertices]; bv = BVHTree.FromPolygons(co, TOR)
    for S in ("Left", "Right"):
        lo = 60.0
        for k, n in dom.items():
            if k % 3 == 0 and n.startswith((S + "ForeArm", S + "Hand")):
                h = bv.find_nearest(co[k], .06)
                if h[0] is not None and h[2] not in RIM: lo = min(lo, math.copysign(h[3], (co[k] - h[0]).dot(h[1])) * 1000)
        gp[S, f] = lo
for S in ("Left", "Right"):
    q = {f: v for (s, f), v in gp.items() if s == S}; w = min(q, key=q.get); print("ПРОВЕРКА рука в теле", S, "наименьший зазор мм", round(q[w], 1), "кадр", w, "| кадров внутри", sum(v < 0 for v in q.values()) * 3)
