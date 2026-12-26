import bpy,os,aud,numpy as np
s=bpy.context.scene; o=os.path.abspath('mix4.wav')
bpy.ops.sound.mixdown(filepath=o,container='WAV',codec='PCM',format='S16')
a=aud.Sound(o).data(); r=48000 if len(a)>450000 else 44100
print('MIX',a.shape,'topp',round(float(np.abs(a).max()),3))
m=np.abs(a).max(1); w=len(m)//240
for i in range(0,240,12): print('MIX f',i+1,[int(v*100) for v in m[i*w:(i+12)*w].reshape(12,-1).max(1)])
