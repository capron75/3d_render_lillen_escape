
import bpy, bmesh, math
from mathutils import Vector, Matrix
D=bpy.data; s=bpy.context.scene
col=D.collections.get('Hus') or D.collections.new('Hus')
if col.name not in s.collection.children: s.collection.children.link(col)
for o in list(col.objects): D.objects.remove(o,do_unlink=True)
def nytt(n):
    m=D.materials.get(n)
    if m: D.materials.remove(m)
    m=D.materials.new(n)
    if m.node_tree is None: m.use_nodes=True
    t=m.node_tree; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); return m,t,b
def enkel(n,rgb,ro=.6):
    m,t,b=nytt(n); b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=ro; return m
class G:
    def __init__(g,t): g.t=t
    def n(g,typ,**k):
        x=g.t.nodes.new(typ)
        for a,v in k.items(): setattr(x,a,v)
        return x
    def l(g,a,b): g.t.links.new(a,b)
    def math(g,op,a,b=None,clamp=False):
        x=g.n('ShaderNodeMath',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: g.l(v,x.inputs[i])
        return x.outputs[0]
    def ramp(g,f,stops):
        x=g.n('ShaderNodeValToRGB'); e=x.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p; q.color=(*c,1)
        g.l(f,x.inputs[0]); return x.outputs[0]
    def mul(g,a,fac):
        x=g.n('ShaderNodeVectorMath',operation='SCALE'); g.l(a,x.inputs[0]); g.l(fac,x.inputs['Scale']); return x.outputs[0]
    def bump(g,h,b,dist):
        x=g.n('ShaderNodeBump'); x.inputs['Distance'].default_value=dist; x.inputs['Strength'].default_value=1; g.l(h,x.inputs['Height']); g.l(x.outputs[0],b.inputs['Normal'])
# --- fasad: roda braedor med laekt, UV i meter
def brador(n,rgb,steg=.16,lakt=.30):
    m,t,b=nytt(n); g=G(t); uv=g.n('ShaderNodeUVMap'); uv.uv_map='UVMap'; sp=g.n('ShaderNodeSeparateXYZ'); g.l(uv.outputs[0],sp.inputs[0])
    u=g.math('DIVIDE',sp.outputs[0],steg); fr=g.math('FRACT',u); nr=g.math('FLOOR',u)
    d=g.math('ABSOLUTE',g.math('SUBTRACT',fr,.5))
    h=g.math('MULTIPLY',g.math('SUBTRACT',lakt/2+.03,d),30,True)
    w=g.n('ShaderNodeTexWhiteNoise',noise_dimensions='1D'); g.l(nr,w.inputs['W'])
    mp=g.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(38,1.6,1); g.l(uv.outputs[0],mp.inputs[0])
    no=g.n('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1; no.inputs['Detail'].default_value=5; g.l(mp.outputs[0],no.inputs['Vector'])
    kant=g.math('MULTIPLY',g.math('ABSOLUTE',g.math('SUBTRACT',d,lakt/2+.012)),28,True)
    f=g.math('ADD',g.math('MULTIPLY',w.outputs['Value'],.22),g.math('MULTIPLY',no.outputs[0],.75)); f=g.math('ADD',f,.45); f=g.math('MULTIPLY',f,g.math('ADD',g.math('MULTIPLY',kant,.5),.5))
    c=g.n('ShaderNodeRGB'); c.outputs[0].default_value=(*rgb,1); g.l(g.mul(c.outputs[0],f),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.85
    g.bump(g.math('ADD',h,g.math('MULTIPLY',no.outputs[0],.12)),b,.018); return m
fasad=brador('Fasad_rod',(.36,.055,.035))
# --- sten i grunden
sten,t,b=nytt('Husgrund_sten'); g=G(t); ge=g.n('ShaderNodeNewGeometry'); v=g.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value=4.5; g.l(ge.outputs['Position'],v.inputs['Vector'])
vc=g.n('ShaderNodeTexVoronoi'); vc.inputs['Scale'].default_value=4.5; g.l(ge.outputs['Position'],vc.inputs['Vector']); no=g.n('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=22; g.l(ge.outputs['Position'],no.inputs['Vector'])
sx=g.n('ShaderNodeSeparateColor'); g.l(vc.outputs['Color'],sx.inputs[0]); fog=g.math('MULTIPLY',v.outputs['Distance'],14,True)
f=g.math('MULTIPLY',g.math('ADD',g.math('ADD',g.math('MULTIPLY',sx.outputs[0],.35),g.math('MULTIPLY',no.outputs[0],.5)),.35),g.math('ADD',g.math('MULTIPLY',fog,.6),.4))
c=g.n('ShaderNodeRGB'); c.outputs[0].default_value=(.34,.33,.31,1); g.l(g.mul(c.outputs[0],f),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.9; g.bump(g.math('ADD',fog,g.math('MULTIPLY',no.outputs[0],.3)),b,.02)
# --- takpannor
tak,t,b=nytt('Takpannor'); g=G(t); uv=g.n('ShaderNodeUVMap'); uv.uv_map='UVMap'; sp=g.n('ShaderNodeSeparateXYZ'); g.l(uv.outputs[0],sp.inputs[0])
wx=g.math('ABSOLUTE',g.math('SINE',g.math('MULTIPLY',sp.outputs[0],math.pi/.22))); wy=g.math('FRACT',g.math('DIVIDE',sp.outputs[1],.32)); h=g.math('ADD',g.math('MULTIPLY',wx,.6),g.math('MULTIPLY',wy,.5))
g.l(g.ramp(h,[(0,(.05,.018,.014)),(.6,(.16,.055,.04)),(1,(.24,.09,.065))]),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.75; g.bump(h,b,.04)
vit=enkel('Snickeri_vit',(.80,.79,.75),.5); innertak=enkel('Innertak_vit',(.78,.76,.71),.9); tra=enkel('Bord_tra',(.42,.22,.10),.45); skal=enkel('Skal_bla',(.10,.24,.42),.25); apple=enkel('Apple_rod',(.55,.04,.03),.3)
tapet=D.materials['Tapet_tassar']
def uvs(o,skala):
    me=o.data; L=me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); M=o.matrix_world
    for p in me.polygons:
        k=skala.get(p.material_index)
        if k is None: continue
        n=(M.to_3x3()@p.normal); a=max(range(3),key=lambda i:abs(n[i]))
        for li in p.loop_indices:
            q=M@me.vertices[me.loops[li].vertex_index].co
            L.data[li].uv=((q.y if a==0 else q.x)/k,(q.y if a==2 else q.z)/k)
def lada(n,a,b,mats,val=None,bev=0):
    me=D.meshes.new(n); bm=bmesh.new(); c=[(x+y)/2 for x,y in zip(a,b)]; d=[y-x for x,y in zip(a,b)]
    bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Diagonal((*d,1)))
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,affect='EDGES',profile=.5)
    bm.to_mesh(me); bm.free(); o=D.objects.new(n,me); o.location=c; col.objects.link(o)
    for m in mats: me.materials.append(m)
    if val:
        for p in me.polygons: p.material_index=val(p.normal)
    bpy.context.view_layer.update(); return o
def kula(n,c,r,m,klipp=None):
    me=D.meshes.new(n); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=28,v_segments=18,radius=r)
    if klipp is not None: bmesh.ops.delete(bm,geom=[x for x in bm.verts if x.co.z>klipp],context='VERTS')
    for f in bm.faces: f.smooth=True
    bm.to_mesh(me); bm.free(); me.materials.append(m); o=D.objects.new(n,me); o.location=c; col.objects.link(o)
    if klipp is not None: q=o.modifiers.new('Tjocklek','SOLIDIFY'); q.thickness=.012
    return o
# --- befintliga vaeggar: utsidan roed, fonstersmygen vit
for n in ('Vagg_vanster','Vagg_bak_under','Vagg_bak_over','Vagg_bak_vanster','Vagg_bak_hoger'):
    o=D.objects[n]; me=o.data
    for m in (fasad,vit):
        if m.name not in [x.name if x else '' for x in me.materials]:
            i=next((i for i,x in enumerate(me.materials) if x is None),None)
            if i is None: me.materials.append(m)
            else: me.materials[i]=m
    ix={x.name:i for i,x in enumerate(me.materials) if x}
    ut=Vector((-1,0,0)) if n=='Vagg_vanster' else Vector((0,1,0))
    for p in me.polygons:
        if p.material_index==ix['Tapet_tassar']: continue
        nn=(o.matrix_world.to_3x3()@p.normal).normalized(); p.material_index=ix['Fasad_rod'] if nn.dot(ut)>.9 or (n in('Vagg_bak_vanster',) and nn.x<-.9) else ix['Snickeri_vit']
    uvs(o,{ix['Fasad_rod']:1})
# --- nya vaeggar och tak
o=lada('Vagg_hoger',(2,-2.15,0),(2.15,2.15,2.5),[fasad,tapet],lambda n:1 if n.x<-.9 else 0); uvs(o,{0:1,1:.62})
o=lada('Vagg_fram',(-2.15,-2.15,0),(2,-2,2.5),[fasad,tapet],lambda n:1 if n.y>.9 else 0); uvs(o,{0:1,1:.62})
lada('Innertak',(-2.15,-2.15,2.5),(2.15,2.15,2.55),[innertak])
gr=D.objects['Husgrund']; Mi=gr.matrix_world.inverted()
for v_ in gr.data.vertices:
    q=gr.matrix_world@v_.co; q.x=2.15 if q.x>0 else -2.15; q.y=2.15 if q.y>0 else -2.15; v_.co=Mi@q
gr.data.materials.clear(); gr.data.materials.append(sten)
# --- sadeltak med nock laengs x
def tri(n,x0,x1):
    me=D.meshes.new(n); P=[(x,y,z) for x in (x0,x1) for y,z in ((-2.15,2.55),(2.15,2.55),(0,3.6))]
    me.from_pydata(P,[],[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]); me.materials.append(fasad); o=D.objects.new(n,me); col.objects.link(o); bpy.context.view_layer.update(); uvs(o,{0:1})
tri('Gavel_h',2.0,2.15); tri('Gavel_v',-2.15,-2.0)
sl=(3.6-2.55)/2.15
for sd,n in ((1,'Tak_ut'),(-1,'Tak_fram')):
    y1=2.45; z1=2.55-(y1-2.15)*sl; lg=math.hypot(y1,3.6-z1); me=D.meshes.new(n); T=.07
    P=[(x,sd*y,z+dz) for dz in (.01,.01+T) for x,y,z in ((-2.45,0,3.6),(2.45,0,3.6),(2.45,y1,z1),(-2.45,y1,z1))]
    F=[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me.from_pydata(P,[],F); me.materials.append(vit); me.materials.append(tak); L=me.uv_layers.new(name='UVMap')
    me.polygons[1].material_index=1
    for li,q in zip(me.polygons[1].loop_indices,((0,lg),(4.9,lg),(4.9,0),(0,0))): L.data[li].uv=q
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=D.objects.new(n,me); col.objects.link(o)
    lada('Vindskiva_'+n,(-2.45,min(sd*y1,sd*(y1+.025)),z1-.07),(2.45,max(sd*y1,sd*(y1+.025)),z1+.085),[vit])
# --- snickerier paa utsidan
Y=2.15
for n,a,b in (('Foder_v',(-.52,Y,.80),(-.425,Y+.025,2.12)),('Foder_h',(1.0,Y,.80),(1.1,Y+.025,2.12)),('Foder_upp',(-.55,Y,2.02),(1.13,Y+.035,2.13)),('Foder_ned',(-.55,Y-.002,.79),(1.13,Y+.03,.901)),
              ('Knut_h',(2.05,Y,-.1),(2.175,Y+.025,2.5)),('Knut_v',(-2.175,Y,-.1),(-2.05,Y+.025,2.5)),('Knut_h2',(2.15,2.03,-.1),(2.175,Y+.025,2.5)),('Knut_v2',(-2.175,2.03,-.1),(-2.15,Y+.025,2.5)),
              ('Sockel_ut',(-2.17,Y,-.12),(2.17,Y+.03,.03)),('Sockel_fram',(-2.17,-Y-.03,-.12),(2.17,-Y,.03)),('Sockel_h',(Y,-2.17,-.12),(Y+.03,2.17,.03)),('Sockel_v',(-Y-.03,-2.17,-.12),(-Y,2.17,.03))): lada(n,a,b,[vit])
# --- golvlister
for n,a,b in (('List_v',(-2,-2,0),(-1.98,2,.09)),('List_h',(1.98,-2,0),(2,2,.09)),('List_f',(-2,-2,0),(2,-1.98,.09)),('List_b',(-2,1.98,0),(2,2,.09))): lada(n,a,b,[vit])
# --- bord, stol och skal
bx,by=1.32,-.15; W,Dp,H=.95,.8,.72
lada('Bord_skiva',(bx-W/2,by-Dp/2,H-.04),(bx+W/2,by+Dp/2,H),[tra],bev=.008)
for i,(x,y) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))): lada(f'Bord_ben_{i+1}',(bx+x*(W/2-.07)-.028,by+y*(Dp/2-.07)-.028,0),(bx+x*(W/2-.07)+.028,by+y*(Dp/2-.07)+.028,H-.04),[tra],bev=.005)
sx_,sy=.62,-.15
lada('Stol_sits',(sx_-.19,sy-.19,.42),(sx_+.19,sy+.19,.455),[vit],bev=.008)
for i,(x,y) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))): lada(f'Stol_ben_{i+1}',(sx_+x*.16-.018,sy+y*.16-.018,0),(sx_+x*.16+.018,sy+y*.16+.018,.42),[vit])
lada('Stol_rygg',(sx_-.19,sy-.19,.70),(sx_-.165,sy+.19,.86),[vit],bev=.006)
for i,y in enumerate((-.17,.17)): lada(f'Stol_stolpe_{i+1}',(sx_-.19,sy+y-.015,.45),(sx_-.165,sy+y+.015,.72),[vit])
kula('Skal',(bx+.08,by+.05,H+.125),.125,skal,.0)
for i,(x,y,z) in enumerate(((-.04,.0,.075),(.05,.035,.075),(.01,-.05,.08),(.01,.01,.13))): kula(f'Apple_{i+1}',(bx+.08+x,by+.05+y,H+z),.042,apple)
# --- tavla paa fonstervaeggen (motiv: sol oever groen kulle)
def skiva(n,cx,cz,rx,rz,y,m,z0=None):
    me=D.meshes.new(n); P=[]
    for i in range(48):
        w=2*math.pi*i/48; z=cz+rz*math.sin(w); P.append((cx+rx*math.cos(w),y,z if z0 is None else max(z,z0)))
    me.from_pydata(P,[],[tuple(range(48))]); me.materials.append(m); o=D.objects.new(n,me); col.objects.link(o)
tx,tz=-1.25,1.52
lada('Tavla_ram',(tx-.27,1.965,tz-.21),(tx+.27,2,tz+.21),[tra],bev=.006)
lada('Tavla_himmel',(tx-.235,1.960,tz-.175),(tx+.235,1.966,tz+.175),[enkel('Tavla_bla',(.35,.60,.78),.8)])
skiva('Tavla_sol',tx+.10,tz+.07,.05,.05,1.958,enkel('Tavla_gul',(.90,.62,.10),.8))
skiva('Tavla_kulle',tx,tz-.175,.234,.15,1.957,enkel('Tavla_gron',(.16,.36,.08),.8),tz-.175)
# --- groena oegon
m,t,b=nytt('Katt_ogon_grona'); g=G(t); tc=g.n('ShaderNodeTexCoord'); sp=g.n('ShaderNodeSeparateXYZ'); g.l(tc.outputs['Object'],sp.inputs[0])
r=g.math('SQRT',g.math('ADD',g.math('MULTIPLY',sp.outputs[0],sp.outputs[0]),g.math('MULTIPLY',sp.outputs[2],sp.outputs[2]))); r=g.math('DIVIDE',r,.014)
c=g.ramp(r,[(.0,(.50,.70,.06)),(.52,(.42,.68,.07)),(.74,(.08,.52,.09)),(.90,(.03,.34,.07)),(1,(.005,.06,.015))]); g.l(c,b.inputs['Base Color']); g.l(c,b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.22; b.inputs['Roughness'].default_value=.08
def kurva(o,path,i):
    ad=o.animation_data
    for l in ad.action.layers:
        for k in l.strips:
            for c in k.channelbags:
                if c.slot_handle!=ad.action_slot.handle: continue
                for f in c.fcurves:
                    if f.data_path==path and f.array_index==i: return f
Q=1.22
for sd in 'hv':
    e=D.objects['Katt_oga_'+sd]; p=D.objects['Katt_pupill_'+sd]; e.data.materials.clear(); e.data.materials.append(m)
    if not e.get('stora_ogon'):
        e['stora_ogon']=1
        for o,ny in ((e,.68),(p,.74)):
            f=kurva(o,'scale',2)
            for x in f.keyframe_points:
                if x.co.x>=235 and .39<x.co.y<.51: x.co.y=ny
                x.co.y*=Q
            f.update(); f=kurva(o,'scale',0)
            o.scale[0]=Q*(.86 if o is p else 1); o.scale[1]=Q
        p.location.y-=.0035
result={'nya':len(col.objects),'oga':[kurva(D.objects['Katt_oga_h'],'scale',i) is not None for i in range(3)],'pup_loc_anim':kurva(D.objects['Katt_pupill_h'],'location',1) is not None}
