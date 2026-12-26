import bpy,sys,os
a,b=map(int,sys.argv[-2:]); s=bpy.context.scene; r=s.render
r.resolution_x,r.resolution_y,r.resolution_percentage=960,540,100; s.eevee.taa_render_samples=16
i=r.image_settings
if hasattr(i,'media_type'): i.media_type='IMAGE'
r.use_overwrite=False; i.file_format="PNG"; s.frame_start,s.frame_end=a,b; r.filepath=os.path.abspath('bilder3')+os.sep+'f_'
bpy.ops.render.render(animation=True)
