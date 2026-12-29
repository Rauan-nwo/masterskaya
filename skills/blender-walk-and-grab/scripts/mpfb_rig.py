import bpy, addon_utils, sys
bpy.ops.wm.read_homefile(use_empty=True)
addon_utils.enable("bl_ext.user_default.mpfb", default_set=False)
bpy.ops.mpfb.create_human()
h=next(o for o in bpy.data.objects if o.type=='MESH')
bpy.context.view_layer.objects.active=h; h.select_set(True)
bpy.context.scene.MPFB_ADR_standard_rig='mixamo_unity'
print("риг", bpy.ops.mpfb.add_standard_rig())
a=next((o for o in bpy.data.objects if o.type=='ARMATURE'),None)
print("ЧЕЛОВЕК",h.name,len(h.data.vertices),[round(x,2) for x in h.dimensions],"формы",len(h.data.shape_keys.key_blocks) if h.data.shape_keys else 0)
print("РИГ",a and a.name,len(a.data.bones)); print("КОСТИ",[b.name for b in a.data.bones])
print("ОПЕРАТОРЫ",[x for x in dir(bpy.ops.mpfb) if any(k in x for k in('expr','face','skin','cloth','target','shape','material'))])
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
