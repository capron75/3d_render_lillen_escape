
import bpy, os, tempfile, numpy as np
def film(name, frames, cols=2, W=800, H=450):
    D=bpy.data; s=bpy.context.scene; r=s.render; old=(r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.eevee.taa_render_samples); T=[]
    try:
        r.resolution_x,r.resolution_y,r.resolution_percentage=W,H,100; s.eevee.taa_render_samples=16
        for f in frames:
            s.frame_set(f); p=os.path.join(tempfile.gettempdir(),'fl.png'); r.filepath=p; bpy.ops.render.render(write_still=True)
            im=D.images.load(p,check_existing=False); x=np.empty(W*H*4,dtype=np.float32); im.pixels.foreach_get(x); T.append(x.reshape(H,W,4)); D.images.remove(im)
    finally:
        r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.eevee.taa_render_samples=old; s.frame_set(1)
    a=np.concatenate([np.concatenate(T[i:i+cols],1) for i in range(0,len(T),cols)][::-1],0); im=D.images.new('tmp_sheet',a.shape[1],a.shape[0]); im.pixels.foreach_set(a.ravel())
    p=os.path.join(tempfile.gettempdir(),name); im.filepath_raw=p; im.file_format='PNG'; im.save(); D.images.remove(im); return p
