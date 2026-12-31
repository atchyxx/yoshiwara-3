"""Shop-sign atlas (8 x 4 cells): generic trade words only, no real shop names. Rows 1-2 ink on wood, rows 3-4 white on dyed cloth."""
import bpy,os,glob,unicodedata,math
H=os.path.dirname(os.path.abspath(__file__));OUT=os.path.abspath(H+'/../web/assets/tex/sign.jpg')
TR=['蕎麦','寿司','御菓子','薬種','書物','質','湯','酒','煙草','髪結','豆腐','小間物','紙','青物','御茶','御料理']
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
F=next(g for g in glob.glob('/System/Library/Fonts/*.ttc') if '明朝' in unicodedata.normalize('NFC',g));font=bpy.data.fonts.load(F)
def em(n,c):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;N.clear();e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);o=N.new('ShaderNodeOutputMaterial');m.node_tree.links.new(e.outputs[0],o.inputs[0]);return m
ink,white=em('i',(.012,.010,.010)),em('w',(.86,.83,.74));BG=[em('b%d'%i,c) for i,c in enumerate([(.42,.27,.14),(.52,.36,.20),(.34,.21,.11),(.60,.46,.28)])]+[em('n%d'%i,c) for i,c in enumerate([(.018,.035,.10),(.26,.055,.03),(.03,.07,.05),(.12,.06,.03)])]
for r in range(4):
    for c in range(8):
        i=(r%2)*8+c;cx,cy=c+.5,(3-r)*2+1;bpy.ops.mesh.primitive_plane_add(size=1,location=(cx,cy,-.1));p=bpy.context.object;p.scale=(1,2,1);p.data.materials.append(BG[(0 if r<2 else 4)+(i*3+i//4)%4])
        t=TR[i];n=len(t);h=min(.78,1.75/n)
        for j,ch in enumerate(t):
            cu=bpy.data.curves.new('t','FONT');cu.body=ch;cu.font=font;cu.size=h*1.02;cu.offset=.006;cu.align_x='CENTER';cu.align_y='CENTER';o=bpy.data.objects.new('t',cu);o.location=(cx,cy+(n-1)*h/2-j*h,0);s.collection.objects.link(o);cu.materials.append(ink if r<2 else white)
cd=bpy.data.cameras.new('c');cd.type='ORTHO';cd.ortho_scale=8;co=bpy.data.objects.new('c',cd);co.location=(4,4,5);s.collection.objects.link(co);s.camera=co
s.render.engine='BLENDER_EEVEE';s.render.resolution_x=s.render.resolution_y=2048;s.view_settings.view_transform='Standard';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90;s.render.filepath=OUT;bpy.ops.render.render(write_still=True)
