import bpy, time, sys
sc = bpy.context.scene
print("engines:", [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items])
sc.render.engine = 'BLENDER_EEVEE'
print("view transforms:", [v.identifier for v in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items_static] if False else '')
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.eevee.taa_render_samples = 32
sc.render.filepath = sys.argv[-1]
t=time.time(); bpy.ops.render.render(write_still=True); print("render s", time.time()-t)
import gpu; print("gpu:", gpu.platform.renderer_get(), gpu.platform.backend_type_get())
print([p for p in dir(sc.eevee) if not p.startswith('_')])
