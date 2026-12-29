import bpy, sys
SRC, OUT, A, Z = sys.argv[-4:]; bpy.ops.wm.open_mainfile(filepath=SRC); sc = bpy.context.scene; sc.frame_start, sc.frame_end = int(A), int(Z); sc.render.filepath = OUT; sc.eevee.taa_render_samples = min(sc.eevee.taa_render_samples, 32); sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(animation=True)
