import bpy,os
s=bpy.context.scene; r=s.render; s.sequence_editor_create(); st=s.sequence_editor.strips
d=os.path.abspath('bilder3'); fs=sorted(os.listdir(d)); assert len(fs)==240,len(fs)
q=st.new_image('f',os.path.join(d,fs[0]),1,1)
for f in fs[1:]: q.elements.append(f)
r.resolution_x,r.resolution_y,r.resolution_percentage=960,540,100; r.fps=24; s.frame_start,s.frame_end=1,240; s.view_settings.view_transform='Standard'
i=r.image_settings
if hasattr(i,'media_type'): i.media_type='VIDEO'
i.file_format='FFMPEG'; r.ffmpeg.format='MPEG4'; r.ffmpeg.codec='H264'; r.ffmpeg.constant_rate_factor='HIGH'
o=r'C:\Users\marti\learn\3d_render_lillen_escape\lillen_escape_utkast4.mp4'; assert not os.path.exists(o); r.filepath=o
st.new_sound('ljud',os.path.abspath('mix4.wav'),2,1); r.ffmpeg.audio_codec='AAC'; r.ffmpeg.audio_bitrate=192; r.ffmpeg.audio_channels='STEREO'; bpy.ops.render.render(animation=True)
import aud,numpy as np
a=aud.Sound(o).data(); print('FILM ljud',a.shape,round(float(np.abs(a).max()),3))
c=bpy.data.movieclips.load(o); print('FILM',c.frame_duration,tuple(c.size),c.fps)
