import bpy,sys,time
t=time.time(); out=sys.argv[sys.argv.index('--')+1]
for o in bpy.data.objects: print(o.type,o.name,len(o.data.polygons) if o.type=='MESH' else '',[m.type for m in o.modifiers],o.hide_render)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE' and o.animation_data and o.animation_data.action]; print('скелеты с движением',[(a.name,a.animation_data.action.name,tuple(a.animation_data.action.frame_range)) for a in arm])
hero=[o for o in bpy.data.objects if o.type=='MESH' and any(m.type=='ARMATURE' and m.object in arm for m in o.modifiers)]
print('герой',[h.name for h in hero],[len(h.data.polygons) for h in hero],bpy.context.scene.render.fps)
for h in hero:
    n=len(h.data.polygons)
    if n>120000:
        d=h.modifiers.new('dec','DECIMATE'); d.ratio=120000/n; bpy.context.view_layer.objects.active=h; h.modifiers.move(len(h.modifiers)-1,0); bpy.ops.object.modifier_apply(modifier='dec')
for im in bpy.data.images:
    if im.size[0]>2048: im.scale(2048,2048)
bpy.ops.object.select_all(action='DESELECT')
for o in hero+[m.object for h in hero for m in h.modifiers if m.type=='ARMATURE']: o.hide_set(False); o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out,use_selection=True,export_animations=True,export_animation_mode='ACTIVE_ACTIONS',export_frame_range=True,export_apply=False,export_image_format='JPEG',export_jpeg_quality=90)
print('готово',round(time.time()-t,1),[len(h.data.polygons) for h in hero])
