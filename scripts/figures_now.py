"""Present-day people for the streets of Gion: summer clothes, a few visitors in kimono. All adults, all invented. Usage: -- part/parts. Output data/figures_now/NN.npz
Same space and joint codes as figures.py: facing +y, feet at the origin, metres."""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import figures as fg
from figures import Fig,nets,ell,cap,rbox,U,D,ss,prof,drape,cyl_uv,pl_uv,face_uv,head_fn,hand,bake,B,F4,ARM
OUT=os.path.abspath(fg.H+'/../data/figures_now')
WH,NAVY,BLK,BEI,DEN,GRN,GRY,BRN=(.86,.85,.82),(.09,.12,.21),(.055,.055,.065),(.66,.58,.45),(.17,.24,.36),(.26,.32,.20),(.42,.43,.45),(.33,.22,.15)
skuv=lambda Q,c:np.tile(np.array(((c%4+.985)/4,1-(c//4+.985)/2)),(*Q.shape,1))
# ---------- today's hair; origin between the eyes
def hair(kind,w):
    def f(p):
        x,y,z=p;ax=np.abs(x);q=(ax,y,z);g={'short':.011,'crop':.006,'bun':.008,'tail':.008}.get(kind,.014);d=ell(p,(0,-.018,.042),(.0735*w+g,.092+g,.076+g*1.15))
        line=(.050 if kind in('short','crop') else .058)+.006*np.sin(x*70+1)-2.2*x*x;d=D(d,np.maximum(np.maximum(ax-.0635*w,z-line),-(y-.004)),.006)
        ear=ell((ax,y,z),(.080*w,.000,-.012),(.018,.020,.032))
        if kind in('short','crop'):d=np.maximum(d,-ear);d=np.maximum(d,-(z+.052-.35*np.maximum(y+.03,0)));return d-.0022*np.sin(x*95+y*40)*np.sin(y*80+z*50)
        if kind=='bob':d=U(d,ell(q,(.066*w,-.024,-.034),(.026,.056,.070)),.02);d=U(d,ell(p,(0,-.078,-.030),(.066,.040,.075)),.02);d=D(d,np.maximum(np.maximum(ax-.0585*w,z-line),-(y+.000)),.006);return np.maximum(d,-(z+.092))-.0016*np.sin(x*120+y*60)
        if kind=='long':d=U(d,ell(q,(.066*w,-.034,-.050),(.024,.046,.095)),.02);d=U(d,rbox(p,(0,-.092,-.090),(.072,.026,.140),.024),.03);return D(d,np.maximum(np.maximum(ax-.0585*w,z-line),-(y+.000)),.006)-.0018*np.sin(x*130+y*30)
        d=np.maximum(d,-ear);d=np.maximum(d,-(z+.050))
        if kind=='bun':return U(d,ell(p,(0,-.112,.060),(.040,.036,.038)),.008)
        return np.minimum(U(d,cap(p,(0,-.105,.055),(0,-.135,.030),.020,.024),.01),cap(p,(0,-.135,.030),(0,-.140,-.110),.024,.012))
    return f
def head(F,M_,o):
    tr=lambda V:V@M_[:3,:3].T+M_[:3,3];V,Q=nets(head_fn(o),(-.095,-.125,-.185),(.095,.118,.125),.0030);F.add(tr(V),Q,'face',o['skin'],face_uv(V,Q,o['cell']),5200,330)
    V,Q=nets(hair(o['hair'],o['wide']),(-.125,-.175,-.255 if o['hair']=='long' else -.135),(.125,.100,.160),.0042);uv=np.stack([np.where(np.abs(V[:,0])>.045,V[:,2],V[:,0])*5,V[:,1]*2.2],1)[Q];F.add(tr(V),Q,'hair' if sum(o['hc'])>=3 else 'kimA',o['hc'],uv,2400,240)
def turn(r,k=1.):
    yw,pt,rl=r.uniform(-.26,.26)*k,r.uniform(-.08,.01),r.uniform(-.05,.05);cy,sy,cp,sp,cr,sr=math.cos(yw),math.sin(yw),math.cos(pt),math.sin(pt),math.cos(rl),math.sin(rl)
    A=np.array([[cy,-sy,0],[sy,cy,0],[0,0,1]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cr,0,sr],[0,1,0],[-sr,0,cr]]);T=np.eye(4);T[:3,:3]=A;T[:3,3]=np.array((0,-.030,1.345))+A@np.array((0,.034,.125));return T
def modern(seed,fem,top=WH,low=DEN,cut='pants',sl='short',hr='short',hc=(1,1,1),skin=(1,1,1),cell=0,arms=('down','down'),prop=(),pose='stand',shoe=WH,hem=.80,pat='kimA',jacket=None,hat=None):
    r=np.random.default_rng(seed);F=Fig();W=.90 if fem else 1.;S=(.965 if fem else 1.03)*r.uniform(.975,1.03);sit=pose=='bench';dz=-.315 if sit else 0.;hem=.955 if cut in('skirt','dress') and not sit else hem;sway=0 if sit else r.uniform(-.014,.014);skin=np.array(skin,float)
    K=[(.72,.158,.126,-.006),(.84,(.170 if fem else .164)*(.96 if fem else 1),.130,-.006),(.97,.140*(W if fem else 1.05),.108,0),(1.10,.160*W,.116 if not fem else .120,0),(1.22,.176*W,.110,-.006),(1.285,.150*W,.088,-.012),(1.33,.085,.068,-.018),(1.36,.058,.058,-.02)];P=prof(K);lo,hi=(-.29,-.29,.0),(.29,.30,1.40)
    smooth=drape(P,r,0,0.,False,.5,1.40);V,Q=nets(lambda p:np.maximum(np.maximum(smooth(p)+.010,1.10-p[2]),p[2]-1.335),(-.17,-.13,1.08),(.17,.13,1.36),.009);F.add(V,Q,'face',skin,skuv(Q,cell),300,30)
    # top
    neck_=lambda p:ell(p,(0,.030,1.362),(.070,.088,.060 if not fem else .078));c=np.array(top);z0=hem
    b0=drape(P,r,5,.0065,False,z0,1.350,(.99,1.12),thick=.005 if hem<.9 else .002);V,Q=nets(lambda p:np.maximum(b0(p),-neck_(p)),lo,hi,.0095);F.add(V,Q,pat,c,cyl_uv(V,Q),3000,170)
    # lower body
    lc=np.array(low)
    if sit:
        q=lambda p:U(rbox(p,(0,.02,.800),(.160,.130,.085),.07),np.minimum(cap(p,(-.085,.05,.805),(-.098,.385,.800),.084,.064),cap(p,(.085,.05,.805),(.098,.385,.800),.084,.064)),.04)-.004*np.sin(p[1]*34+p[0]*20);V,Q=nets(q,(-.27,-.20,.66),(.27,.50,.95),.0095);F.add(V,Q,'kimA',lc,pl_uv(V,Q),1800,120)
        if cut in('skirt','dress'):q=lambda p:np.maximum(U(cap(p,(-.085,.385,.800),(-.082,.390,.45),.076,.086),cap(p,(.085,.385,.800),(.082,.390,.45),.076,.086),.10)-.004*np.sin(p[0]*55+1),.47-p[2]);V,Q=nets(q,(-.24,.26,.44),(.24,.52,.90),.0095);F.add(V,Q,'kimA',lc,cyl_uv(V,Q,0,.38),1100,70)
    elif cut in('skirt','dress'):
        q=drape(prof([(.0,.235,.195,0),(.34,.222,.185,0),(.80,.172*(.96),.140,-.004),(.97,.150,.118,0),(1.05,.148,.116,0)]),r,7,.014,False,.34,1.0,(.99,1.2));V,Q=nets(q,(-.31,-.29,.30),(.31,.29,1.03),.0095);F.add(V,Q,'kimA',lc,cyl_uv(V,Q),2600,170)
    else:q=drape(P,r,4,.003,False,.735,.985,(.99,1.2));V,Q=nets(q,lo,hi,.0095);F.add(V,Q,'kimA',lc,cyl_uv(V,Q),900,70)
    for s in(-1,1):
        F.code=(0.,0.) if sit else (0.,2. if s>0 else 4.);kn=(s*.085,.012,.47) if not sit else (s*.098,.385,.800);an=(s*.083,-.018,.085) if not sit else (s*.098,.375,.440);hp=(s*.080,0,.86);fz=.355 if sit else 0.;fy=.395 if sit else 0.;wide=cut=='wide'
        bare=cut in('skirt','dress','shorts');l0=cap
        if not sit and not bare:
            fn=lambda p,s=s:np.maximum(U(cap(p,hp,kn,.084,.064 if not wide else .088),cap(p,kn,an,.062 if not wide else .088,.050 if not wide else .092),.03)-.0016*np.sin(p[2]*74+p[0]*46+s)*np.sin(p[1]*38+p[2]*9)*ss(.62,.40,p[2])-.0012*np.sin(p[2]*58+p[1]*60)*np.exp(-((p[2]-.13)/.07)**2),.055-p[2]);V,Q=nets(fn,(s*.08-.13,-.14,.03),(s*.08+.13,.15,.96),.009);F.add(V,Q,'kimA',lc,cyl_uv(V,Q,s*.08),1500,100)
        elif sit and not bare:
            fn=lambda p:np.maximum(cap(p,kn,an,.062,.052)-.001*np.sin(p[2]*50),.425-p[2]);V,Q=nets(fn,(s*.098-.1,.27,.40),(s*.098+.1,.48,.90),.009);F.add(V,Q,'kimA',lc,cyl_uv(V,Q,s*.098,.38),600,50)
        else:
            if cut=='shorts' and not sit:fn=lambda p:np.maximum(cap(p,hp,kn,.088,.080),.50-p[2]);V,Q=nets(fn,(s*.08-.13,-.14,.47),(s*.08+.13,.15,.96),.009);F.add(V,Q,'kimA',lc,cyl_uv(V,Q,s*.08),800,60)
            a0=(kn[0],kn[1],kn[2]+.10) if not sit else kn;fn=lambda p:U(cap(p,a0,kn,.056,.047),U(cap(p,kn,(an[0],an[1]-.012,(kn[2]+an[2])/2+.06),.047,.048),cap(p,(an[0],an[1]-.010,(kn[2]+an[2])/2+.04),an,.046,.031),.03),.03);V,Q=nets(fn,(s*.09-.1,an[1]-.12,an[2]-.05),(s*.09+.1,kn[1]+.10,a0[2]+.07),.009);F.add(V,Q,'face',skin*(.96,.93,.92),skuv(Q,cell),600,50)
        x=s*(.080 if not sit else .098);fn=lambda p:np.maximum(U(cap(p,(x,fy-.060,fz+.050),(x+s*.014,fy+.115,fz+.036),.042,.034),cap(p,(x,fy-.045,fz+.06),(x,fy-.035,fz+.105),.040,.043),.03),fz+.018-p[2]);V,Q=nets(fn,(x-.08,fy-.14,fz),(x+.08,fy+.18,fz+.17),.007);F.add(V,Q,'kimA',np.array(shoe),pl_uv(V,Q),500,40)
        b=B();b.slab([(x+s*.005+.043*math.cos(t),fy+.026+.135*math.sin(t),fz+.011) for t in np.linspace(0,2*math.pi,15)[:-1]],.020,WH if sum(shoe)>.5 else (.05,.05,.05));F.solid(b.f)
    F.code=(0.,0.)
    # arms
    layer=jacket is not None
    for s,nm in((1,arms[0]),(-1,arms[1])):
        e,w=[np.array(v)*(s*(1. if nm!='down' else .97),1,1) for v in ARM[nm]];e=e*(W,1,1);h=np.array((s*.124*W,-.012,1.248));down=nm=='down'
        def arm(V,s=s,e=e,w=w,h=h,on=down):
            if not on:return np.zeros((len(V),2),F4)
            t=((V-h)@(e-h))/((e-h)@(e-h));f=(w-e)/np.linalg.norm(w-e);return np.stack([s*(ss(-.05,.45,t)+ss(-.05,.06,(V-e)@f)),np.zeros(len(V))],1).astype(F4)
        F.code=arm;R_=.9 if fem else 1.;box=lambda *q:(np.min(q,0)-.11,np.max(q,0)+.11);full=sl=='long' or layer
        if not full:
            m=h+(e-h)*.72;fn=lambda p:np.maximum(cap(p,h,e,.056*R_,.066*R_)-.003*np.sin(p[2]*70+p[0]*20),sum((p[i]-m[i])*(e-h)[i] for i in range(3))/np.linalg.norm(e-h));V,Q=nets(fn,*box(h,e),.009);F.add(V,Q,pat,c,pl_uv(V,Q),700,50)
            fn=lambda p:U(cap(p,h+(e-h)*.55,e,.042*R_,.036*R_),cap(p,e,w,.037*R_,.026*R_),.02);V,Q=nets(fn,*box(h,e,w),.009);F.add(V,Q,'face',skin*(.97,.95,.94),skuv(Q,cell),700,50)
        else:
            cc=np.array(jacket if layer else top);a=e+(w-e)*.93;ax_=(a-e)/np.linalg.norm(a-e);fn=lambda p:np.maximum(U(cap(p,h,e,.058*R_,.053*R_),cap(p,e,a,.052*R_,.043*R_),.03)-.0022*np.sin(p[2]*60+p[1]*45+s)*np.exp(-(sum((p[i]-e[i])**2 for i in range(3))/.014)),sum((p[i]-a[i])*ax_[i] for i in range(3)));V,Q=nets(fn,*box(h,e,w),.009);pr=np.cross(ax_,(1,0,0));pr/=np.linalg.norm(pr);F.add(V,Q,'kimA' if layer else pat,cc,pl_uv(V,Q) if pat=='kimA' else np.stack([((V@pr)*1.+V[:,0]*.6)[Q]*3.3,(V@ax_)[Q]*3.3],2),1200,80)
        F.code=lambda V,s=s,on=down:np.tile(np.array((2.*s if on else 0.,0.),F4),(len(V),1));f=w-e;f/=np.linalg.norm(f);fw=f if nm not in('fold','lap') else np.array((-s*.75,.35,-.30 if nm=='lap' else -.45));n0=len(F.parts)
        hand(F,w-f*.012,fw,dict(down=(s,.25,.1),fold=(0,.8,.6),lap=(0,.35,1),chest=(0,1,.3)).get(nm,(s*.5,.2,1)),s,nm in('pole','carry') or (down and 'tote' in prop and s>0),cell,.82 if fem else .92);q=F.parts[n0];F.parts[n0]=(*q[:3],skin*np.array(q[3]),*q[4:])
    F.code=(0.,0.)
    if layer:
        q=drape(prof([(z,a+.020,b_+.016,y) for z,a,b_,y in K[:5]]+[(1.285,.160*W,.098,-.012),(1.33,.100,.082,-.018),(1.37,.08,.07,-.02)]),r,5,.008,False,.74,1.345,(1.0,1.12));g=lambda p:np.maximum(q(p),-np.maximum(np.abs(p[0])-(.030+.05*ss(1.08,1.32,p[2])+.02*ss(.95,.75,p[2])),-p[1]));V,Q=nets(g,(-.30,-.27,.70),(.30,.25,1.40),.0095);F.add(V,Q,'kimA',np.array(jacket),cyl_uv(V,Q),2200,140)
    T=turn(r,.4 if 'phone' in prop else 1.);F.code=lambda V:np.stack([np.zeros(len(V)),ss(1.335,1.385,V[:,2])],1).astype(F4)
    head(F,T,dict(man=not fem,jaw=r.uniform(.86,.95) if fem else r.uniform(.95,1.12),wide=r.uniform(.96,1.03)*(.96 if fem else 1),nose=r.uniform(-.005,-.001) if fem else r.uniform(-.003,.004),cell=cell,hair=hr,hc=hc,skin=skin));b=B();Hp=lambda q:[tuple(T[:3,:3]@np.array(v)+T[:3,3]) for v in q]
    if hat:
        N_=18;R=lambda a,b_,z,y=-.016:[(a*math.cos(i*2*math.pi/N_),y+b_*math.sin(i*2*math.pi/N_),z) for i in range(N_)];br=.155 if hat!='cap' else 0;hcl=dict(straw=(.74,.62,.40),cloth=(.62,.58,.50),cap=(.10,.13,.22))[hat];rg=[R(.088,.106,.060),R(.086,.103,.100),R(.066,.080,.138),R(.005,.005,.146)]
        for a,c_ in zip(rg,rg[1:]):[b.add('folk',Hp([a[i],a[(i+1)%N_],c_[(i+1)%N_],c_[i]]),hcl) for i in range(N_)]
        if br:o_=R(br,br+.02,.050);[b.add('folk',Hp([o_[i],o_[(i+1)%N_],rg[0][(i+1)%N_],rg[0][i]]),np.array(hcl)*.92) for i in range(N_)];k_=R(.0895,.1075,.066),R(.0885,.1060,.084);[b.add('folk',Hp([k_[0][i],k_[0][(i+1)%N_],k_[1][(i+1)%N_],k_[1][i]]),(.12,.10,.10)) for i in range(N_)]
        else:b.slab(Hp([(-.072,.050,.062),(.072,.050,.062),(.060,.125,.052),(0,.150,.048),(-.060,.125,.052)]),.006,hcl)
    F.solid(b.f,(0.,1.));F.code=(0.,0.);b=B();cs=[NAVY,(.20,.26,.18),(.35,.10,.09),BLK,BEI]
    if 'pack' in prop:
        q=lambda p:U(rbox(p,(0,-.195,1.070),(.130,.072,.190),.055),rbox(p,(0,-.262,1.000),(.095,.030,.095),.028),.015)-.003*np.sin(p[0]*40+p[2]*24);V,Q=nets(q,(-.17,-.33,.85),(.17,-.09,1.30),.009);pc=np.array(cs[r.integers(4)]);F.add(V,Q,'kimA',pc*1.1,pl_uv(V,Q),900,70)
        for s in(-1,1):L=[(s*.085,-.13,1.27),(s*.092,-.060,1.335),(s*.095,.055,1.290),(s*.105,.120,1.16),(s*.130,.085,1.00),(s*.135,-.08,.93)];[b.rod(a,c_,.013,pc*.8,n=6) for a,c_ in zip(L,L[1:])]
    if 'sling' in prop:L=[(-.095,.0,1.318),(-.02,.125,1.17),(.085,.135,1.02),(.165,.05,.90)];[b.rod(a,c_,.009,(.13,.09,.07),n=6) for a,c_ in zip(L,L[1:])];L=[(-.095,.0,1.318),(-.03,-.125,1.18),(.08,-.135,1.03),(.165,-.03,.90)];[b.rod(a,c_,.009,(.13,.09,.07),n=6) for a,c_ in zip(L,L[1:])];b.slab([(.190,-.11,.72),(.190,.11,.72),(.185,.10,.90),(.185,-.10,.90)],.065,cs[r.integers(5)])
    if 'phone' in prop:b.slab([(-.036,.262,1.085),(.036,.262,1.085),(.036,.215,1.215),(-.036,.215,1.215)],.009,(.04,.04,.05))
    F.solid(b.f);b=B()
    if 'tote' in prop:
        x=.222*.97;tc=cs[r.integers(5)] if r.random()<.5 else (.78,.74,.64);[b.rod((x,.07+d,.80),(x,.07+d*2.2,.64),.005,np.array(tc)*.8,n=5) for d in(-.03,.03)];b.slab([(x,-.09,.34),(x,.23,.34),(x,.25,.65),(x,-.11,.65)],.075,tc);F.solid(b.f,(2.,0.));b=B()
    if 'parasol' in prop:
        b.rod((.140,.275,1.00),(.085,.120,2.00),.007,(.50,.40,.28),n=6);cx,cy_,cz,n=.085,.120,1.99,16;R1=lambda a,h:[(cx+a*math.cos(i*2*math.pi/n),cy_+a*math.sin(i*2*math.pi/n)+.0,h-.06*a*math.sin(i*2*math.pi/n)) for i in range(n)];rr=[(.50,cz-.20),(.40,cz-.09),(.22,cz-.015),(.012,cz+.015)];pc=[(.80,.76,.68),(.16,.19,.30),(.70,.50,.48)][r.integers(3)]
        for (a,h),(a2,h2) in zip(rr,rr[1:]):q,q2=R1(a,h),R1(a2,h2);[b.add('folk',[q[i],q[(i+1)%n],q2[(i+1)%n],q2[i]],np.array(pc)*(1 if i%2 else .93)) for i in range(n)]
        F.solid(b.f,(0.,6.))
    def place(V):V=np.array(V,float).copy();V[...,0]+=sway*np.clip(V[...,2],0,1.6)**1.5;V[...,2]+=dz;return V*S
    F.meta=[S,dz*S,float(arms[0]=='down' and not sit),float(arms[1]=='down' and not sit),float(fem)];return F,place
def kimono(seed,kind,hr,**k):                                 # visitors in hired summer kimono, today's hair
    old=fg.head;fg.head=lambda F,M_,o:head(F,M_,dict(o,hair=hr,hc=k2,skin=np.ones(3)));k2=(.085,.050,.033) if seed%2 else (1,1,1)
    try:return fg.person(seed,kind,**k)
    finally:fg.head=old
DN,CH,PO,LP,FO=('down','down'),('down','chest'),('pole','down'),('lap','lap'),('fold','fold');H2,H3,G1,G2=(.095,.055,.035),(.34,.21,.10),(.22,.22,.23),(.52,.51,.50);DK,PL,TN=(.56,.47,.42),(1.10,1.10,1.10),(.80,.72,.66)
# v: walks by day and night, u: sun hat or parasol, daytime only, g: stands, s: sits
CAST=[('v',modern,(0,),dict(top=WH,low=NAVY,prop=('pack',),hr='short',cell=0)),('v',modern,(1,),dict(top=(.55,.66,.74),low=BEI,cut='skirt',hr='bob',cell=4,prop=('sling',))),('v',modern,(0,),dict(top=(.62,.67,.72),low=GRY,sl='long',hr='short',hc=G1,cell=1,pat='kimB')),
 ('v',modern,(1,),dict(top=NAVY,low=(.10,.13,.22),cut='dress',hr='long',cell=5,hc=H2,prop=('tote',),shoe=BLK)),('v',modern,(0,),dict(top=GRN,low=BEI,cut='shorts',hr='crop',cell=2,skin=DK,prop=('pack',))),('v',modern,(1,),dict(top=(.80,.70,.58),low=WH,cut='wide',hr='tail',hc=H3,cell=4,skin=PL,prop=('pack',))),
 ('v',modern,(0,),dict(top=WH,low=BLK,jacket=(.13,.14,.18),hr='short',cell=3,shoe=BLK)),('v',modern,(1,),dict(top=WH,low=BLK,cut='wide',jacket=(.52,.47,.40),hr='bob',hc=H2,cell=5,prop=('tote',),shoe=BLK)),('u',modern,(1,),dict(top=(.80,.78,.72),low=(.40,.46,.40),cut='skirt',sl='long',hr='bun',cell=5,arms=PO,prop=('parasol',))),
 ('u',modern,(1,),dict(top=(.68,.60,.66),low=GRY,cut='pants',sl='long',hr='bob',hc=G2,cell=5,hat='cloth',prop=('sling',))),('u',modern,(0,),dict(top=BEI,low=DEN,hr='short',hc=H3,cell=2,skin=PL,hat='straw',prop=('pack',))),('v',modern,(1,),dict(top=(.62,.25,.20),low=DEN,hr='long',cell=4,skin=TN,prop=('sling',))),
 ('k',kimono,('woman','bun'),dict(col=(.62,.68,.76),arms=('down','fold'),pat='kimF',cell=4)),('k',kimono,('woman','bun'),dict(col=(.78,.60,.58),arms=FO,pat='kimF',cell=5)),('k',kimono,('man','short'),dict(col=(.16,.20,.30),arms=DN,pat='kimB',cell=0)),
 ('g',modern,(1,),dict(top=WH,low=(.34,.44,.54),cut='skirt',hr='long',cell=4,arms=('chest','chest'),prop=('phone',))),('g',modern,(0,),dict(top=(.20,.26,.34),low=BEI,hr='short',hc=H2,cell=2,arms=('chest','chest'),prop=('phone','pack'))),('g',modern,(0,),dict(top=(.72,.74,.72),low=BLK,hr='short',cell=0,arms=FO)),
 ('s',modern,(1,),dict(top=(.76,.72,.62),low=NAVY,cut='skirt',hr='bob',cell=5,arms=LP,pose='bench',hem=.78)),('s',modern,(0,),dict(top=(.46,.54,.62),low=GRY,sl='long',hr='short',hc=G1,cell=1,arms=LP,pose='bench',hem=.78))]
if __name__=='__main__':
    i,n=map(int,sys.argv[sys.argv.index('--')+1].split('/'))
    for j,(t,fn,a,o) in enumerate(CAST):
        if j%n==i:F,pl=fn(3000+j*7,*a,**o);print('fig',j,t,bake(F,pl,f'{OUT}/{j:02d}.npz'),flush=True)
