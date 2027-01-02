"""Banners, steles, boards, wall paintings and trade signs for present-day Yoshiwara (16 x 16 units -> today.jpg).
The wall paintings are newly drawn (clouds, waves, carp, lotus), not copies of the real ones; shop words are generic."""
import bpy,os,glob,unicodedata,math,numpy as np
H=os.path.dirname(os.path.abspath(__file__));OUT=os.path.abspath(H+'/../web/assets/tex/today.jpg')
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;r=np.random.default_rng(8)
F=next(g for g in glob.glob('/System/Library/Fonts/*.ttc') if '明朝' in unicodedata.normalize('NFC',g));font=bpy.data.fonts.load(F)
MT={};Z=[0.]
def mt(c):
    c=tuple(round(float(x)*(.72 if max(c)<.7 else .92),3) for x in c)
    if c not in MT:
        m=bpy.data.materials.new('m');m.use_nodes=True;N=m.node_tree.nodes;N.clear();e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);o=N.new('ShaderNodeOutputMaterial');m.node_tree.links.new(e.outputs[0],o.inputs[0]);MT[c]=m
    return MT[c]
def poly(P,c):
    Z[0]+=.0004;cu=bpy.data.curves.new('p','CURVE');cu.dimensions='2D';cu.fill_mode='FRONT';sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
    for q,(x,y) in zip(sp.points,P):q.co=(x,y,0,1)
    sp.use_cyclic_u=True;o=bpy.data.objects.new('p',cu);o.location=(0,0,Z[0]);cu.materials.append(mt(c));s.collection.objects.link(o)
def smooth(P,n=6):
    P=np.array(P,float);R=[]
    for i in range(len(P)):
        a,b,c,d=P[i-1],P[i],P[(i+1)%len(P)],P[(i+2)%len(P)]
        for k in range(n):t=k/n;R.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(R)
def text(t,cx,cy,w,h,c,vert=True,bold=.008):
    n=len(t);e=min(w,h/n) if vert else min(h,w/n)
    for j,ch in enumerate(t):
        Z[0]+=.0004;cu=bpy.data.curves.new('t','FONT');cu.body=ch;cu.font=font;cu.size=e*1.06;cu.offset=bold;cu.align_x='CENTER';cu.align_y='CENTER';o=bpy.data.objects.new('t',cu);o.location=(cx,cy+(n-1)*e/2-j*e,Z[0]) if vert else (cx+(n-1)*e/2-j*e,cy,Z[0]);cu.materials.append(mt(c));s.collection.objects.link(o)
rect=lambda x0,y0,x1,y1,c:poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],c)
disc=lambda x,y,a,b,c,t=0.:poly([(x+a*math.cos(u)*math.cos(t)-b*math.sin(u)*math.sin(t),y+a*math.cos(u)*math.sin(t)+b*math.sin(u)*math.cos(t)) for u in np.linspace(0,6.283,26)[:-1]],c)
INK=(.02,.018,.02);PAP=(.72,.60,.40);SK=(.86,.74,.60)

def lines(x0,y0,x1,y1,n,c):                                  # stands for body text that is not reproduced
    for i in range(n):
        x=x1-(x1-x0)*(i+.5)/n;y=y1
        while y>y0+.1:l=r.uniform(.18,.5);rect(x-.018,max(y-l,y0),x+.018,y,c);y-=l+.06
RD=(.66,.05,.06);BL=(.36,.56,.80);WT=(.90,.89,.86);ST=(.50,.49,.46);DS=(.17,.17,.18)
for k,(bg,c,a,b) in enumerate(((RD,WT,'弁財天','吉原神社'),(BL,(.03,.05,.14),'吉原観音',''),(WT,RD,'吉原神社',''))):
    rect(k,12,k+1,16,bg);text('奉納'[::-1],k+.5,15.68,.5,.25,c,False,.004);text(a,k+.5,14.0 if not b else 14.35,.80,3.0 if not b else 2.2,c);b and text(b,k+.5,12.62,.34,1.05,c,True,.004)
def stone(x,y0,y1,bg,t,c,w=.62):
    rect(x,y0,x+1,y1,bg);[disc(x+r.uniform(0,1),r.uniform(y0,y1),r.uniform(.01,.05),r.uniform(.01,.04),tuple(np.array(bg)*r.uniform(.8,1.2))) for _ in range(90)];text(t,x+.5,(y0+y1)/2+.1,w,(y1-y0)*.80,c,True,.006)
stone(3,12,16,ST,'見返り柳',(.07,.07,.07),.74);stone(4,12,16,DS,'花吉原名残碑',(.66,.64,.58));stone(5,12,16,(.60,.57,.52),'吉原神社',(.60,.06,.04),.72);stone(7,12,16,DS,'震災殃死者追悼',(.66,.64,.58),.5)
rect(6,12,7,16,(.05,.05,.055));text('よし原大門',6.5,14,.74,3.5,WT)
for k,t in enumerate(('逢初桜','お穴様')):rect(8+k,14,9+k,16,(.62,.46,.28));text(t,8.5+k,15,.62,1.7,INK)
rect(8,12,10,14,(.74,.10,.08));rect(8,13.72,10,14,(.05,.16,.10));rect(8,12,10,12.28,(.05,.16,.10));[text('吉原神社',8.5+q,13,.40,1.25,WT) for q in(0,1)]
for k,t in enumerate(('新吉原花園池跡','見返り柳')):x=10+k*3;rect(x,12,x+3,16,(.56,.56,.54));rect(x+.08,12.08,x+2.92,15.92,(.66,.66,.63));text(t,x+2.55,14.3,.42,2.9 if k==0 else 1.9,INK);lines(x+.3,12.4,x+2.2,15.5,9,(.20,.20,.20))
def cloud(x,y,a,c,c2):
    for dx,dy,s in((-.9,0,.55),(-.3,.16,.8),(.4,.10,.7),(1.0,-.02,.5),(0,-.14,.7)):disc(x+dx*a,y+dy*a,a*s*.62,a*s*.36,c2);disc(x+dx*a,y+dy*a+.02,a*s*.56,a*s*.31,c)
def wave(y,c,a,ph,x0,x1):poly([(x0,8.5)]+[(x,y+a*math.sin(x*2.1+ph)+.5*a*math.sin(x*4.7+ph*2)) for x in np.linspace(x0,x1,60)]+[(x1,8.5)],c)
def carp(x,y,a,t,c):
    R=lambda P:[(x+a*(u*math.cos(t)-v*math.sin(t)),y+a*(u*math.sin(t)+v*math.cos(t))) for u,v in P];poly(smooth(R([(1,0),(.6,.26),(0,.30),(-.7,.10),(-1.25,.40),(-1.05,0),(-1.3,-.34),(-.7,-.08),(0,-.26),(.6,-.22)])),c);poly(smooth(R([(.3,.22),(-.05,.5),(-.15,.24)])),c);disc(*R([(.72,.06)])[0],a*.05,a*.05,INK);[poly(smooth(R([(.35-.3*i,.20),(.2-.3*i,0),(.35-.3*i,-.18),(.28-.3*i,0)])),WT) for i in range(4)]
def lotus(x,y,a,c):[poly(smooth([(x,y),(x+a*.24*math.cos(q+1.57)+a*.6*math.cos(q),y+a*.24*math.sin(q+1.57)+a*.6*math.sin(q)),(x+a*math.cos(q),y+a*math.sin(q)),(x+a*.24*math.cos(q-1.57)+a*.6*math.cos(q),y+a*.24*math.sin(q-1.57)+a*.6*math.sin(q))]),tuple(np.array(c)*(1-.1*abs(q-1.57)))) for q in(.15,2.99,.62,2.52,1.1,2.04,1.57)]
for k in(0,1):                                               # two long walls, 8 x 3
    x=8*k;rect(x,8.5,x+8,11.5,(.88,.90,.90) if k==0 else (.91,.86,.74));[disc(x+r.uniform(0,8),r.uniform(9.6,11.5),r.uniform(.2,.7),r.uniform(.1,.3),(.80,.88,.92) if k==0 else (.95,.80,.66)) for _ in range(16)]
    if k==0:
        disc(x+6.3,10.65,.50,.50,(.90,.66,.30));[cloud(x+a,b,s_,(.95,.80,.84),(.80,.48,.58)) for a,b,s_ in((1.1,10.7,.75),(3.4,11.0,.6),(5.0,10.3,.55),(7.3,10.9,.5))]
        for i,c in enumerate(((.72,.16,.30),(.95,.72,.30),(.25,.52,.62))):P=[(x+.5+7*t,9.95+.45*math.sin(t*7+i*.35)+i*.10) for t in np.linspace(0,1,50)];poly(P+[(a,b-.075-.05*math.sin(j*.3)) for j,(a,b) in list(enumerate(P))[::-1]],c)      # drifting sashes
        for y,c,a,p in((9.35,(.28,.56,.72),.10,0),(9.10,(.16,.40,.60),.09,1.4),(8.85,(.08,.24,.44),.08,2.6)):wave(y,c,a,p,x,x+8)
    else:
        for y,c,a,p in((10.2,(.44,.66,.66),.10,.6),(9.6,(.24,.48,.54),.10,2.),(9.0,(.12,.30,.40),.08,3.1)):wave(y,c,a,p,x,x+8)
        carp(x+2.3,10.0,.62,.35,(.78,.22,.12));carp(x+5.3,9.8,.70,2.75,(.86,.52,.16));carp(x+3.9,9.1,.45,.1,(.20,.20,.22));[disc(x+a,b,s_,s_*.45,(.20,.42,.26)) for a,b,s_ in((.9,9.5,.55),(6.9,9.5,.6),(4.2,10.3,.4))];lotus(x+.9,9.7,.6,(.93,.60,.68));lotus(x+6.9,9.75,.65,(.95,.72,.78));lotus(x+4.2,10.45,.40,(.96,.84,.86));[cloud(x+a,b,.45,(.96,.92,.84),(.86,.60,.44)) for a,b in((1.5,11.1),(4.6,11.2),(7.2,11.0))]
SG=[('食堂',(.72,.16,.08),WT),('喫茶',(.20,.12,.08),(.92,.80,.55)),('旅館',(.88,.86,.80),(.08,.08,.10)),('理容',(.86,.88,.90),(.10,.20,.52)),('酒店',(.10,.14,.30),WT),('薬局',(.88,.90,.88),(.06,.42,.22)),('写真館',(.92,.90,.84),(.35,.08,.10)),('印刷',(.14,.32,.52),WT),('和菓子',(.30,.14,.20),(.93,.86,.74)),('駐車場',(.05,.28,.62),WT),('歯科',(.92,.93,.94),(.05,.40,.58)),('不動産',(.95,.78,.10),(.10,.10,.10)),('青果',(.12,.42,.18),WT),('書店',(.88,.84,.74),(.12,.12,.12)),('花店',(.93,.80,.84),(.25,.35,.18)),('洗濯',(.30,.62,.78),WT)]
for k,(t,bg,c) in enumerate(SG):rect(k,5.3,k+1,8.3,bg);text(t,k+.5,6.8,.78,2.5,c)
for k,(t,bg,c) in enumerate((('吉原神社',(.20,.11,.06),(.90,.70,.30)),('吉原弁財天',(.20,.11,.06),(.90,.70,.30)),('吉原大門',(.04,.16,.52),WT))):rect(4*k,3.6,4*k+4,5.1,(.78,.56,.20) if k<2 else WT);rect(4*k+.12,3.72,4*k+3.88,4.98,bg);text(t[::-1],4*k+2,4.35,3.2,.95,c,False)
for k,bg in enumerate(((.80,.82,.84),(.66,.07,.08),(.06,.22,.50))):   # drink machines
    x=2*k;rect(x,0,x+2,3.4,bg);rect(x+.12,1.35,x+1.88,3.25,(.92,.94,.95))
    for j in range(3):[rect(x+.2+i*.2,1.45+j*.62,x+.34+i*.2,1.9+j*.62,[(.75,.12,.10),(.12,.32,.62),(.20,.46,.20),(.85,.65,.15),(.30,.16,.08),(.9,.9,.9)][r.integers(6)]) for i in range(8)]
    rect(x+.2,.25,x+1.8,.62,(.06,.06,.07));rect(x+1.45,.8,x+1.75,1.2,(.15,.15,.16))
cd=bpy.data.cameras.new('c');cd.type='ORTHO';cd.ortho_scale=16;co=bpy.data.objects.new('c',cd);co.location=(8,8,20);s.collection.objects.link(co);s.camera=co;cd.clip_end=100
s.render.engine='BLENDER_EEVEE';s.render.resolution_x=s.render.resolution_y=2048;s.view_settings.view_transform='Standard';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90;s.render.filepath=OUT;bpy.ops.render.render(write_still=True)
