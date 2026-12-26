import bpy,os,aud,numpy as np
s=bpy.context.scene; o=os.path.abspath('mix4.wav')
bpy.ops.sound.mixdown(filepath=o,container='WAV',codec='PCM',format='S16')
a=aud.Sound(o).data(); r=48000 if len(a)>450000 else 44100
print('MIX',a.shape,'topp',round(float(np.abs(a).max()),3))
m=np.abs(a).max(1); w=len(m)//s.frame_end
for i in range(0,s.frame_end,12): print("MIX f",i+1,[int(m[j*w:(j+1)*w].max()*100) for j in range(i,min(i+12,s.frame_end))])
