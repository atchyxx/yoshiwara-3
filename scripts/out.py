"""Materials + mesh export shared by the present-day and Edo scenes."""
from geo import *
import bmesh
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;TX=A+'/tex/'
MC={}
def mat(n):
    if n not in MC:MC[n]=mat_(n)
    return MC[n]
def mat_(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;P=next(x for x in N if x.type=='BSDF_PRINCIPLED')
    def img(f,nc=False):
        t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(TX+f,check_existing=True)
        if nc:t.image.colorspace_settings.name='Non-Color'
        return t
    flat={'arcade':(.80,.80,.76,.45),'wood':(.10,.055,.03,.6),'wire':(.02,.02,.02,.6),'cloth':(1,1,1,.92),'iron':(.10,.10,.105,.42),'collide':(1,1,1,1),'folk':(1,1,1,.85),'ink':(1,1,1,.8),'water':(.045,.055,.045,.07),'vermil':(.62,.095,.035,.45),'bronze':(1,1,1,.52),'gold':(.80,.52,.18,.30),'lacquer':(.60,.085,.035,.38),'enamel':(.80,.80,.78,.35)}
    glowm={'rlamp':((1,.20,.12),.95,30),'lamp':((.95,.92,.84),1.15,9),'lantern':((1,.47,.17),1.0,26),'shoji':((1,.80,.52),.95,5)};alias={'willow':'leaf','rock':'conc','plaster':'conc','stone':'conc','hall':'washi','bamboo':'washi','paper':'washi','shoji':'washi','lamp':'washi','lantern':'washi','rlamp':'washi'}.get(n,n)
    vc=N.new('ShaderNodeVertexColor');vc.layer_name='Col';mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;L.new(vc.outputs[0],mx.inputs[6])
    em=N.new('ShaderNodeValue');em.name='EMI';em.outputs[0].default_value=0
    if n in flat:
        c=flat[n];mx.inputs[7].default_value=(*c[:3],1);P.inputs['Roughness'].default_value=c[3]
        if n=='gold':P.inputs['Metallic'].default_value=1
        if n=='bronze':P.inputs['Metallic'].default_value=.35
        if n=='arcade':L.new(mx.outputs[2],P.inputs['Emission Color']);k=N.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=.35;L.new(em.outputs[0],k.inputs[0]);L.new(k.outputs[0],P.inputs['Emission Strength'])
    elif n in('ground','roof','eground'):
        L.new(img({'ground':'ground.jpg','roof':'ortho.jpg','eground':'eground.jpg'}[n]).outputs[0],mx.inputs[7]);P.inputs['Roughness'].default_value=.9
        if n!='roof':gm=N.new('ShaderNodeMix');gm.data_type='RGBA';gm.blend_type='MULTIPLY';gm.inputs[0].default_value=1;L.new(img('glow_now.jpg' if n=='ground' else 'glow_edo.jpg').outputs[0],gm.inputs[6]);L.new(mx.outputs[2],gm.inputs[7]);L.new(gm.outputs[2],P.inputs['Emission Color']);k=N.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=2.2 if n=='ground' else .45;L.new(em.outputs[0],k.inputs[0]);L.new(k.outputs[0],P.inputs['Emission Strength'])
    elif n=='face':L.new(img('face.jpg').outputs[0],mx.inputs[7]);P.inputs['Roughness'].default_value=.52;P.inputs['Subsurface Weight'].default_value=.12;P.inputs['Subsurface Radius'].default_value=(.012,.005,.003)
    elif n=='sign':L.new(img('sign.jpg').outputs[0],mx.inputs[7]);P.inputs['Roughness'].default_value=.85
    elif n in('today','todayl'):
        L.new(img('today.jpg').outputs[0],mx.inputs[7]);P.inputs['Roughness'].default_value=.8
        if n=='todayl':L.new(mx.outputs[2],P.inputs['Emission Color']);k=N.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=1.2;L.new(em.outputs[0],k.inputs[0]);L.new(k.outputs[0],P.inputs['Emission Strength'])
    elif n in('sakura','hakage'):t=img(n+'.png');L.new(t.outputs[0],mx.inputs[7]);L.new(t.outputs[1],P.inputs['Alpha']);P.inputs['Roughness'].default_value=.9
    else:
        L.new(img(alias+'_c.jpg').outputs[0],mx.inputs[7]);sp_=N.new('ShaderNodeSeparateColor');L.new(img(alias+'_r.jpg',1).outputs[0],sp_.inputs[0]);L.new(sp_.outputs[1],P.inputs['Roughness'])
        nm=N.new('ShaderNodeNormalMap');nm.inputs[0].default_value=.8;L.new(img(alias+'_n.jpg',1).outputs[0],nm.inputs[1]);L.new(nm.outputs[0],P.inputs['Normal'])
        if n in glowm:   # looks calm to the camera, but lights the lane with its real strength
            tint,vis,cast=glowm[n];t2=N.new('ShaderNodeMix');t2.data_type='RGBA';t2.blend_type='MULTIPLY';t2.inputs[0].default_value=1;L.new(mx.outputs[2],t2.inputs[6]);t2.inputs[7].default_value=(*tint,1);L.new(t2.outputs[2],P.inputs['Emission Color'])
            lp=N.new('ShaderNodeLightPath');mr=N.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=cast;mr.inputs['To Max'].default_value=vis;L.new(lp.outputs['Is Camera Ray'],mr.inputs['Value']);k=N.new('ShaderNodeMath');k.operation='MULTIPLY';L.new(em.outputs[0],k.inputs[0]);L.new(mr.outputs['Result'],k.inputs[1]);L.new(k.outputs[0],P.inputs['Emission Strength'])
        elif os.path.exists(TX+alias+'_e.jpg'):
            L.new(img(alias+'_e.jpg').outputs[0],P.inputs['Emission Color'])
            gate=None;GR=dict(apt=(4,2),off=(8,2),glass=(8,4),res=(4,2),ryo=(4,2),gres=(2,1),gshop=(4,1)).get(n)
            if GR:   # each window switches on by a hash of its cell and the building colour
                ux=N.new('ShaderNodeUVMap');sc_=N.new('ShaderNodeVectorMath');sc_.operation='MULTIPLY';sc_.inputs[1].default_value=(*GR,1);fl=N.new('ShaderNodeVectorMath');fl.operation='FLOOR';wn=N.new('ShaderNodeTexWhiteNoise');wn.noise_dimensions='4D';lt=N.new('ShaderNodeMath');lt.operation='LESS_THAN';lt.inputs[1].default_value=.62 if n=='ryo' else .5 if n=='gshop' else .3
                sd=N.new('ShaderNodeMath');sd.operation='MULTIPLY';sd.inputs[1].default_value=977;L.new(vc.outputs[0],sd.inputs[0]);L.new(ux.outputs[0],sc_.inputs[0]);L.new(sc_.outputs[0],fl.inputs[0]);L.new(fl.outputs[0],wn.inputs[0]);L.new(sd.outputs[0],wn.inputs['W']);L.new(wn.outputs[0],lt.inputs[0])
                gate=N.new('ShaderNodeMath');gate.operation='MULTIPLY';L.new(lt.outputs[0],gate.inputs[0]);L.new(em.outputs[0],gate.inputs[1])
            k=N.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=.95 if n!='glass' else .6;L.new((gate or em).outputs[0],k.inputs[0]);L.new(k.outputs[0],P.inputs['Emission Strength'])
    if n=='ground':      # close-range asphalt inside the lane mask
        uv_=N.new('ShaderNodeUVMap');sc2=N.new('ShaderNodeVectorMath');sc2.operation='MULTIPLY';sc2.inputs[1].default_value=((X1-X0)/2.4,(Y1-Y0)/2.4,1);L.new(uv_.outputs[0],sc2.inputs[0]);T={}
        for f_,nc in(('c',0),('n',1),('r',1)):T[f_]=img('asph_'+f_+'.jpg',nc);L.new(sc2.outputs[0],T[f_].inputs[0])
        ms=N.new('ShaderNodeSeparateColor');L.new(img('lane.jpg',1).outputs[0],ms.inputs[0]);am=N.new('ShaderNodeMix');am.data_type='RGBA';L.new(ms.outputs[0],am.inputs[0]);L.new(mx.outputs[2],am.inputs[6]);L.new(T['c'].outputs[0],am.inputs[7]);L.new(am.outputs[2],P.inputs['Base Color'])
        rs=N.new('ShaderNodeSeparateColor');L.new(T['r'].outputs[0],rs.inputs[0]);rm_=N.new('ShaderNodeMix');rm_.data_type='FLOAT';L.new(ms.outputs[0],rm_.inputs[0]);rm_.inputs[2].default_value=.9;L.new(rs.outputs[1],rm_.inputs[3]);L.new(rm_.outputs[0],P.inputs['Roughness'])
        nn=N.new('ShaderNodeNormalMap');L.new(ms.outputs[0],nn.inputs[0]);L.new(T['n'].outputs[0],nn.inputs[1]);L.new(nn.outputs[0],P.inputs['Normal'])
        inv=N.new('ShaderNodeMath');inv.operation='MULTIPLY_ADD';inv.inputs[1].default_value=-.88;inv.inputs[2].default_value=1;L.new(ms.outputs[0],inv.inputs[0]);k2=N.new('ShaderNodeMath');k2.operation='MULTIPLY';L.new(k.outputs[0],k2.inputs[0]);L.new(inv.outputs[0],k2.inputs[1]);L.new(k2.outputs[0],P.inputs['Emission Strength'])
    elif n=='eground':   # trodden earth close up
        uv_=N.new('ShaderNodeUVMap');sc2=N.new('ShaderNodeVectorMath');sc2.operation='MULTIPLY';sc2.inputs[1].default_value=(1570/2.6,1520/2.6,1);L.new(uv_.outputs[0],sc2.inputs[0]);t=img('soil_c.jpg');nt=img('soil_n.jpg',1);[L.new(sc2.outputs[0],q.inputs[0]) for q in(t,nt)]
        d=N.new('ShaderNodeMix');d.data_type='RGBA';d.blend_type='MULTIPLY';d.inputs[0].default_value=1;L.new(mx.outputs[2],d.inputs[6]);g=N.new('ShaderNodeHueSaturation');g.inputs['Saturation'].default_value=.3;g.inputs['Value'].default_value=2.9;L.new(t.outputs[0],g.inputs['Color']);L.new(g.outputs[0],d.inputs[7]);L.new(d.outputs[2],P.inputs['Base Color']);nn=N.new('ShaderNodeNormalMap');L.new(nt.outputs[0],nn.inputs[1]);L.new(nn.outputs[0],P.inputs['Normal'])
    elif n in('apt','off','gshop','res','gres'):    # today's walls, lifted towards daylight photographs
        q=N.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type='MULTIPLY';q.inputs[0].default_value=1;q.inputs[7].default_value=(*[1.45 if n in('apt','off','gshop') else 1.2]*3,1);L.new(mx.outputs[2],q.inputs[6]);L.new(q.outputs[2],P.inputs['Base Color'])
    else:L.new(mx.outputs[2],P.inputs['Base Color'])
    return m
def figmesh(name,m,v,t,u,c,g=None):               # one indexed figure part
    me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(t.size);me.loops.foreach_set('vertex_index',t.ravel());me.polygons.add(len(t));me.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype=np.int32));me.uv_layers.new(name='UVMap').uv.foreach_set('vector',u.ravel())
    if g is not None:me.uv_layers.new(name='rig').uv.foreach_set('vector',g[t.ravel()].ravel())
    ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER');ca.data.foreach_set('color',np.c_[c[t.ravel()],np.ones(t.size,np.float32)].astype(np.float32).ravel());me.update(calc_edges=True);me.validate()
    bm=bmesh.new();bm.from_mesh(me)
    if m in('folk','lantern'):bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0004)
    if m in('folk','lantern'):bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    if m=='folk':me.set_sharp_from_angle(angle=.8)
    me.materials.append(mat(m));ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob);return ob
def export(M,name,crowd=(),figs='figures'):      # 'pNN@material' keys are figures at the origin; crowd = [figure,x,y,z,turn] copies live in the .blend only
    tot=0
    for n,b in M.items():
        v=np.array(b['v'],np.float32);cnt=np.array(b['n'],np.int32);me=bpy.data.meshes.new(n);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(len(v));me.loops.foreach_set('vertex_index',np.arange(len(v),dtype=np.int32));me.polygons.add(len(cnt));me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(cnt)[:-1]].astype(np.int32))
        uv=me.uv_layers.new(name='UVMap');uv.uv.foreach_set('vector',np.array(b['u'],np.float32).ravel());ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER');ca.data.foreach_set('color',np.array(b['c'],np.float32).ravel());me.update(calc_edges=True);me.validate()
        full,n=n,n.split('@')[-1]
        if n=='folk':
            bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0008);bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=.95)
        if n in('ground','leaf','bronze','rock'):
            bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.001);bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
        ob=bpy.data.objects.new(full.replace('@','_'),me);sc.collection.objects.link(ob);me.materials.append(mat(n));ob.hide_render=n=='collide' or '@' in full;tr=int((cnt-2).sum());tot+=tr;print(f'  {n:8s} {tr}')
    for i in range(len(os.listdir(f'{H}/../data/{figs}')) if crowd else 0):     # each figure twice: h = close up, p = from a distance
        z=np.load(f'{H}/../data/{figs}/{i:02d}.npz')
        for key in z.files:
            if key=='meta':continue
            l,m,s_=key.split('@')
            if s_=='v':ob=figmesh(f"{'hp'[int(l)]}{i:02d}_{m}",m,z[key],z[f'{l}@{m}@t'],z[f'{l}@{m}@u'],z[f'{l}@{m}@c'],z[f'{l}@{m}@r']);ob.hide_render=True
    print('triangles',tot);cp=[]
    import pose;PM={}
    def walking(t,ph,st):                                # close-up figure frozen in one of six phases of its stride
        k=(t,int(ph*6)%6)
        if k not in PM:
            z=np.load(f'{H}/../data/{figs}/{t:02d}.npz');sc_,dz,dr,dl,fem=z['meta'];p=pose.walk(k[1]/6+.04,st,(dr,dl),fem>.5);p=pose.hachi(p,k[1]/6+.04) if dz>.12 else p;PM[k]=[]
            for key in z.files:
                if key.startswith('0@') and key.endswith('@v'):m=key.split('@')[1];g=lambda s:z[f'0@{m}@{s}'];ob=figmesh('crowdw',m,pose.bend(g('v'),g('r'),p,sc_,min(dz,0)).astype(np.float32),g('t'),g('u'),g('c'));PM[k].append(ob.data);bpy.data.objects.remove(ob)
        return PM[k]
    for t,x,y,z,h,*wk in crowd:
        if wk:
            for me in walking(t,*wk):q=bpy.data.objects.new('crowd',me);q.location=(x,y,z);q.rotation_euler=(0,0,h);cp.append(q)
            continue
        for ob in [o for o in sc.collection.objects if o.name.startswith('h%02d_'%t)]:q=bpy.data.objects.new('crowd',ob.data);q.location=(x,y,z);q.rotation_euler=(0,0,h);cp.append(q)
    for q in cp:sc.collection.objects.link(q)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(H+'/../'+name+'.blend'));bpy.ops.file.make_paths_relative();bpy.ops.wm.save_mainfile()
    for q in cp:bpy.data.objects.remove(q)
    bpy.ops.export_scene.gltf(filepath=A+'/'+name+'.glb',export_format='GLB',export_image_format='NONE',export_vertex_color='ACTIVE',export_yup=True,export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=6,export_draco_position_quantization=17,export_draco_texcoord_quantization=16,export_draco_normal_quantization=9,export_animations=False)
    print('GLB',os.path.getsize(A+'/'+name+'.glb')/1e6,'MB total',round(time.time()-t0),'s')
