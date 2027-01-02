import bpy,sys,math,os
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];shots=a[0].split(',');W=int(a[1]);SP=int(a[2]);R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../renders')
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
for d in p.devices:d.use=True
s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='GPU';c.samples=SP;c.use_denoising=True;c.max_bounces=5;c.sample_clamp_indirect=6
s.render.resolution_x=W;s.render.resolution_y=W*9//16;[setattr(s.render,k,False) for k in dir(s.render) if k.startswith('use_stamp_')];s.view_settings.view_transform='AgX';s.view_settings.look='AgX - High Contrast';s.render.use_persistent_data=True
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links;N.clear();bg=N.new('ShaderNodeBackground');wo=N.new('ShaderNodeOutputWorld');L.new(bg.outputs[0],wo.inputs[0]);sk=N.new('ShaderNodeTexSky');sk.sky_type='MULTIPLE_SCATTERING';sk.sun_disc=False
mxs=N.new('ShaderNodeMix');mxs.data_type='RGBA';mxs.inputs[0].default_value=.38;L.new(sk.outputs[0],mxs.inputs[6]);mxs.inputs[7].default_value=(5.5,5.9,6.4,1)
l=bpy.data.lights.new('sun','SUN');l.angle=.009;sun=bpy.data.objects.new('sun',l);s.collection.objects.link(sun)
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);s.collection.objects.link(cam);s.camera=cam;cd.clip_end=90000;cd.clip_start=.2
bpy.ops.mesh.primitive_plane_add(size=160000,location=(0,0,-1));fp=bpy.context.object;fm=bpy.data.materials.new('far');fm.use_nodes=True;fp.data.materials.append(fm)
next(n for n in fm.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.16,.165,.17,1)
HZ=[]
for m in bpy.data.materials:
    if not m.node_tree:continue
    n=m.node_tree.nodes;k=m.node_tree.links;o=next((x for x in n if x.type=='OUTPUT_MATERIAL'),None)
    if not o or not o.inputs[0].links:continue
    src=o.inputs[0].links[0].from_socket;cdn=n.new('ShaderNodeCameraData');ex=n.new('ShaderNodeMath');ex.operation='DIVIDE';pw=n.new('ShaderNodeMath');pw.operation='EXPONENT';neg=n.new('ShaderNodeMath');neg.operation='MULTIPLY';neg.inputs[1].default_value=-1
    k.new(cdn.outputs['View Distance'],ex.inputs[0]);k.new(ex.outputs[0],neg.inputs[0]);k.new(neg.outputs[0],pw.inputs[0]);e_=n.new('ShaderNodeEmission');ms=n.new('ShaderNodeMixShader');lp=n.new('ShaderNodeLightPath');inv=n.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;k.new(pw.outputs[0],inv.inputs[1]);cm=n.new('ShaderNodeMath');cm.operation='MULTIPLY';k.new(inv.outputs[0],cm.inputs[0]);k.new(lp.outputs['Is Camera Ray'],cm.inputs[1])
    k.new(cm.outputs[0],ms.inputs[0]);k.new(src,ms.inputs[1]);k.new(e_.outputs[0],ms.inputs[2]);k.new(ms.outputs[0],o.inputs[0]);HZ.append((ex,e_))
import json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import plan
EJ=json.load(open(R+'/../web/assets/edo.json'));at=lambda a,b,z:(*plan.W(a,b),z)
V={'aerial':(at(-235,-190,165),at(62,8,0),34),'block':(at(-60,60,85),at(70,-6,0),30),'naka':(at(-33,-3.7,4.35),at(10,-2.3,5.2),24),'gate':(at(-61,-9.3,4.6),at(-43,.6,5.1),24),'street':(at(1.2,26,4.35),at(-3.0,42,4.7),22),'willow':(at(-158,-60,6.65),at(-146,-44,6.4),26),'ageya':(at(88,30,4.35),at(83,48,4.1),24),'dochu':(at(56.6,4.4,4.35),at(50.6,2.5,4.15),27),'hari':(tuple(EJ['hari'][0][:2])+(4.3,),tuple(EJ['hari'][0][3:]),24)}
if os.path.exists(R+'/../web/assets/now.json'):           # present-day views at walking height
    NJ=json.load(open(R+'/../web/assets/now.json'));nv=NJ.get('views')
    if nv:
        sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));E_=lambda p,z:(p[0],p[1],z);B_=nv['benten'];J_=nv['shrine'];gb,gj=NJ['benten'][2]-8,NJ['shrine'][2]-8;bp=lambda s,t,z:(-220.6+.97*s+.243*t,-275.6-.243*s+.97*t,gb+z);wl=NJ['willow'];q_=plan.W(-60,0)
        V.update(nbenten=(bp(8.6,5.9,1.65),bp(9.5,10.5,3.1),20),nkannon=(bp(8.2,5.6,1.7),bp(9.4,10.5,5.2),45),ngate=(bp(-6.5,6.9,1.7),bp(6,6.6,2.0),24),nhall=(bp(10.6,8.6,1.65),bp(15.3,4,2.0),22),njinja=(E_(J_[0],gj+1.65),tuple(J_[1]),24),njinja2=((-188.6,-158.6,gj+1.7),(-193.6,-154.2,gj+3.0),22),nwillow=((wl[0]-7,wl[1]-3,4.6),(wl[0],wl[1],5.4),24),nnaka=(at(-34,-3.6,4.4),at(20,1,5.2),24),nomon=(at(-30,-2.5,4.4),at(-44,5.5,5.6),24))
for sh in shots:
    v,t=sh.split('-')[1:];loc,tg,ln=V[v]
    cam.location=loc;cam.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler();cd.lens=ln
    for n in list(N):
        if n.type=='RGB':N.remove(n)
    for o_ in s.objects:
        if o_.name.startswith('crowd'):o_.hide_render=(o_.location-Vector(loc)).length<2.6
    if t=='day':
        el,az=30,235;sk.sun_elevation=math.radians(el);sk.sun_rotation=math.radians(az);L.new(mxs.outputs[2],bg.inputs[0]);bg.inputs[1].default_value=.085;l.energy=5.4;l.color=(1,.89,.74);em=0;s.view_settings.exposure=.55 if v[0]=='n' or v in('street','naka','gate','hari','ageya','dochu') else .15;hz=(.62,.74,.90,1);hd=14000
    else:
        el,az=35,150;[L.remove(x) for x in list(bg.inputs[0].links)];bg.inputs[0].default_value=(.045,.075,.17,1);bg.inputs[1].default_value=.55;l.energy=.06;l.color=(.6,.72,1);em=1;s.view_settings.exposure=.9;hz=(.030,.045,.095,1);hd=3600
    for ex,e_ in HZ:ex.inputs[1].default_value=hd;e_.inputs[0].default_value=hz
    e,z=math.radians(el),math.radians(az);sun.rotation_euler=Vector((-math.sin(z)*math.cos(e),-math.cos(z)*math.cos(e),-math.sin(e))).to_track_quat('-Z','Y').to_euler()
    for m in bpy.data.materials:
        if m.node_tree and 'EMI' in m.node_tree.nodes:m.node_tree.nodes['EMI'].outputs[0].default_value=em
    s.render.filepath=f'{R}/{sh}.png';bpy.ops.render.render(write_still=True)
