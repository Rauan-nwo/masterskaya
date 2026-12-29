"""Одежда из вспомогательной сетки MPFB, глаза, волосы, материалы, комната, свет, две камеры."""
import bpy, sys, json, os, math
from mathutils import Vector, Matrix
SRC, DST = sys.argv[-2:]; bpy.ops.wm.open_mainfile(filepath=SRC); sc = bpy.context.scene
d = json.load(open(os.path.join(os.path.dirname(SRC), "act.json"))); F = Vector(d["fwd"]); L = Vector(d["lat"]); U = Vector((0, 0, 1)); XA = d["XA"]; GZ = d["GZ"]
body = next(o for o in bpy.data.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)); me = body.data
gi = {g.index: g.name for g in body.vertex_groups}; HAND = ("Hand",); show = set(); kind = {}
for v in me.vertices:
    g = {gi[x.group]: x.weight for x in v.groups}; bones = {k[10:]: w for k, w in g.items() if k.startswith("mixamorig:")}
    dom = max(bones, key=bones.get) if bones else ""
    k = None
    if "helper-tights" in g: k = "cloth"
    elif "helper-l-eye" in g or "helper-r-eye" in g: k = "eye"
    elif any("eyelashes" in x for x in g): k = "lash"
    elif "helper-upper-teeth" in g or "helper-lower-teeth" in g: k = "teeth"
    elif "body" in g and (any(h in dom for h in ("Hand", "Head", "Neck", "Jaw", "Eye", "Orbic")) or v.co.z > 1.36 or (dom.endswith("ForeArm") and bones.get(dom, 0) < .9)): k = "skin"
    if k: show.add(v.index); kind[v.index] = k
vg = body.vertex_groups.new(name="SHOW"); vg.add(list(show), 1.0, 'REPLACE')
for m in body.modifiers:
    if m.type == 'MASK': m.vertex_group = "SHOW"; m.invert_vertex_group = False; m.show_render = m.show_viewport = True; m.threshold = .5
def mat(name, col, rough, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    for k, v in kw.items(): b.inputs[k].default_value = v
    return m, b
skin, b = mat("skin", (.60, .36, .26), .52, **{"Subsurface Weight": .18, "Subsurface Scale": .012}); b.inputs["Subsurface Radius"].default_value = (1, .35, .2)
nt = skin.node_tree; n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 260; n.inputs["Detail"].default_value = 6
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .10; bp.inputs["Distance"].default_value = .0006; nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
sweater, b = mat("sweater", (.13, .22, .30), .86); nt = sweater.node_tree; w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 90; w.inputs["Distortion"].default_value = 1.5
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .002; nt.links.new(w.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
# низ свитера ровной линией по исходной высоте (Generated), а не по граням
zs = [v.co.z for v in me.vertices]; g0 = (.955 - min(zs)) / (max(zs) - min(zs)); b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
at = me.attributes.new("restz", "FLOAT", "POINT"); at.data.foreach_set("value", zs); tc = nt.nodes.new("ShaderNodeAttribute"); tc.attribute_name = "restz"; g0 = .955; gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = g0; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
nt.links.new(tc.outputs["Fac"], gt.inputs[0]); nt.links.new(gt.outputs[0], mx.inputs["Factor"])
mx.inputs[6].default_value = (.035, .04, .055, 1); mx.inputs[7].default_value = (.13, .22, .30, 1); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
MATS = [skin, sweater, mat("pants", (.05, .055, .07), .8)[0], mat("shoes", (.10, .05, .03), .42)[0], mat("hair", (.030, .016, .009), .78)[0], mat("eyewhite", (.80, .78, .74), .12)[0], mat("iris", (.10, .055, .025), .08)[0], mat("lash", (.01, .008, .006), .7)[0], mat("teeth", (.75, .70, .62), .3)[0]]
me.materials.clear()
for m in MATS: me.materials.append(m)
eyes = {s: [v.co for v in me.vertices if f"helper-{s}-eye" in [gi.get(x.group) for x in v.groups]] for s in "lr"}; front = {s: min(c.y for c in eyes[s]) for s in "lr"}
cen = {s: sum(eyes[s], Vector()) / len(eyes[s]) for s in "lr"}
for p in me.polygons:
    ks = [kind.get(i) for i in p.vertices]; k = max(set(ks), key=ks.count); c = p.center; idx = 0
    if k == "cloth": idx = 3 if c.z < .085 else 1
    elif k == "hair": idx = 4
    elif k == "eye":
        s = "l" if c.x > 0 else "r"; idx = 6 if (c - Vector((cen[s].x, front[s], cen[s].z))).length < .0060 else 5
    elif k == "lash": idx = 7
    elif k == "teeth": idx = 8
    p.material_index = idx; p.use_smooth = True
sub = body.modifiers.new("sub", 'SUBSURF'); sub.levels = 0; sub.render_levels = 1
# короткие волосы: копия кожи головы с толщиной
hair = MATS[4]; cap = body.copy(); cap.data = body.data.copy(); cap.name = "HAIR"; sc.collection.objects.link(cap); cap.animation_data_clear()
if cap.data.shape_keys: cap.data.shape_keys.animation_data_clear() if cap.data.shape_keys.animation_data else None
hy = [v.co.y for v in me.vertices if v.co.z > 1.56 and kind.get(v.index) == "skin"]; y0, y1 = min(hy), max(hy); ztop = max(v.co.z for v in me.vertices if kind.get(v.index) == "skin")
def scalp(c):
    q = (c.y - y0) / (y1 - y0)                              # 0 лоб, 1 затылок
    line = ztop - .052 if q < .22 else (ztop - .052 - (q - .22) * .16 if q < .55 else ztop - .105 - (q - .55) * .19)
    return c.z > line and not (.30 < q < .62 and abs(c.x) > .066 and c.z < ztop - .085)
cv = [v.index for v in cap.data.vertices if kind.get(v.index) == "skin" and v.co.z > 1.45 and scalp(v.co)]
hg = cap.vertex_groups.new(name="CAP"); hg.add(cv, 1.0, 'REPLACE')
for m in cap.modifiers:
    if m.type == 'MASK': m.vertex_group = "CAP"
sd = cap.modifiers.new("so", 'SOLIDIFY'); sd.thickness = .016; sd.offset = 1.0; cap.modifiers.move(len(cap.modifiers) - 1, len(cap.modifiers) - 2)
cap.data.materials.clear(); cap.data.materials.append(hair)
for p in cap.data.polygons: p.material_index = 0
nt = hair.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); tc = nt.nodes.new("ShaderNodeTexCoord"); mp_ = nt.nodes.new("ShaderNodeMapping"); mp_.inputs["Scale"].default_value = (150, 10, 10); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .8; bp.inputs["Distance"].default_value = .004; nt.links.new(tc.outputs["Object"], mp_.inputs[0]); nt.links.new(mp_.outputs[0], nz.inputs["Vector"]); nt.links.new(nz.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
def box(name, lat, fwd, z0, z1, wl, wf, m):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name
    o.matrix_world = Matrix.Translation(L * lat + F * fwd + U * (GZ + (z0 + z1) / 2)) @ Matrix([L, F, U]).transposed().to_4x4() @ Matrix.Diagonal((wl, wf, z1 - z0, 1)); o.data.materials.append(m); return o
wall = mat("wall", (.52, .45, .36), .9)[0]; floor = mat("floor", (.24, .15, .09), .45)[0]
box("floor", 0, 1, -.1, 0, 9, 9, floor); box("wallL", 2.3, 1, 0, 3, .1, 9, wall); box("wallB", 0, -2.2, 0, 3, 9, .1, wall)
def area(n, pos, tgt, size, e, col):
    l = bpy.data.lights.new(n, 'AREA'); l.size = size; l.energy = e; l.color = col; o = bpy.data.objects.new(n, l); sc.collection.objects.link(o); o.matrix_world = Matrix.Translation(pos) @ (tgt - pos).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
T = F * XA + U * (GZ + 1.25)
area("key", T + F * 1.9 - L * 1.3 + U * 1.1, T, 1.1, 95, (1, .86, .70)); area("fill", T - L * 2.2 - F * 1.4 + U * .6, T, 2.2, 34, (.70, .82, 1)); area("rim", T + L * 1.6 - F * 1.5 + U * 1.3, T, .8, 80, (1, .78, .55))
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.32, .36, .44, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .45; sc.world = w
def cam(name, a, b, ta, tb, lens, f0, f1):
    c = bpy.data.objects.new(name, bpy.data.cameras.new(name)); sc.collection.objects.link(c); c.data.lens = lens; c.data.clip_start = .05; c.rotation_mode = 'QUATERNION'
    for f, pos, t in ((f0, a, ta), (f1, b, tb)):
        c.location = pos; c.rotation_quaternion = (t - pos).to_track_quat('-Z', 'Y'); c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_quaternion", frame=f)
    return c
z = lambda h: U * (GZ + h)
A = cam("camA", F * .55 - L * 3.3 + z(1.15), F * (XA - .15) - L * 3.0 + z(1.18), F * .45 + z(.88), F * (XA - .05) + z(.90), 34, 1, 62)
Bc = cam("camB", F * (XA + 1.55) - L * 1.10 + z(1.42), F * (XA + 1.38) - L * .98 + z(1.38), F * (XA + .10) - L * .03 + z(1.27), F * (XA + .10) - L * .03 + z(1.27), 36, 62, 204)
for c, f in ((A, 1), (Bc, 62)): mk = sc.timeline_markers.new(c.name, frame=f); mk.camera = c
sc.camera = A; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.eevee.taa_render_samples = 24
try: sc.eevee.use_raytracing = True
except Exception as e: print("rt", e)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = next((x for x in ('AgX - Medium High Contrast',) if x in [i.identifier for i in sc.view_settings.bl_rna.properties['look'].enum_items]), 'None')
bpy.ops.wm.save_as_mainfile(filepath=DST); print("ОДЕТ", len(show))
