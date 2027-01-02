"""Present-day Yoshiwara from PLATEAU LOD1 + GSI data."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from geo import *
from out import export
import plan,today
WF=[];NC=np.array(plan.W(60,0));fronts=[];stats=dict(bldg=0,pitched=0,flat=0,front=0)
def acunit(x,y,z,e,n):
    for i in range(int(rng.integers(1,4))):box('metal',(x+e[0]*i*1.1,y+e[1]*i*1.1),e,n,.42,.17,z,z+.75,(.80,.80,.78))
for b in S['bldg']:
    if b['id'] in today.DROP:continue
    R=[clean(r) for r in b['rings']];P=R[0]
    if len(P)<3 or abs(area(P))<3:continue
    if area(P)<0:P=P[::-1]
    R[0]=P;Hh=b['z1']-b['z0'];ar=area(P);gr=[gz(*p) for p in P];g=min(gr);zb=g-.4;top=b['z1'];cx,cy=np.mean(P,0)
    if top-g<2.2:top=g+2.4
    stats['bldg']+=1;h=top-g;cho=b['cho'] or '';core=False
    # arcades: long, thin, low, unnamed -> translucent canopy
    bb=obb(P);e,n=bb[1],bb[2];L1,L2=bb[4]-bb[3],bb[6]-bb[5]
    if L2>L1:e,n=n,-e;L1,L2=L2,L1
    pr=np.array(P);a0,a1=(pr@e).min(),(pr@e).max();b0,b1=(pr@n).min(),(pr@n).max();am,bmid=(a0+a1)/2,(b0+b1)/2;fillr=ar/max(bb[0],1e-6)
    st=b['st'] if b['st']<100 else max(1,round(h/3.1));st=min(st,max(1,int(h/2.3)))
    arcade=b['cho'] is None and ar>250 and 5<h<13 and sum(math.dist(P[i],P[(i+1)%len(P)]) for i in range(len(P)))**2/ar>75 and sum(isroad(*p) for p in P)>len(P)*.3
    if arcade:
        for t in tess(R):
            t=ccw(t);face('arcade',[(*p,top) for p in t],[uvph(*p) for p in t],W3)
        for i in range(len(P)):
            p,q=P[i],P[(i+1)%len(P)];l=math.dist(p,q);face('metal',[(*p,top-.7),(*q,top-.7),(*q,top+.1),(*p,top+.1)],[(0,0),(l/3,0),(l/3,.2),(0,.2)],(.75,.76,.76))
            for k_ in range(int(l//9)+1):
                f=(k_*9)/l;x,y=p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f;box('metal',(x,y),(1,0),(0,1),.09,.09,gz(x,y),top,(.6,.62,.62),top=False)
        continue
    stc=b['stc'];harukas=False
    wood=stc=='601';pitched=(h<11.5 and st<=3 and ((wood and rng.random()<.92) or (stc in('610','611') and st<=2 and h<9 and ar<220 and rng.random()<.6))) and ar<900 and h>2.6 and fillr>.6
    ryo=core and wood and st<=2 and h>5 and b['use'] in('402','401','403') and ar>35
    planes=None
    if pitched:
        half=(b1-b0)/2;sl=min(.46,2.7/max(half,.5));hip=(ryo and rng.random()<.6 and L1/L2<4) or (rng.random()<.13);rise=sl*half;eave=max(top-rise*.55,g+2.3)
        planes=[(sl*n[0],sl*n[1],eave-sl*b0),(-sl*n[0],-sl*n[1],eave+sl*b1)]
        if hip:planes+=[(sl*e[0],sl*e[1],eave-sl*a0),(-sl*e[0],-sl*e[1],eave+sl*a1)]
        zf=lambda p:min(q[0]*p[0]+q[1]*p[1]+q[2] for q in planes)
        rc=roofcol(P,h);lu=float(rc.mean())
        if ryo:rc=rc*.35+np.array([.27,.28,.30])*.65
        rc=np.clip(rc*1.25+.03,.10,.80);mt='kawara' if (wood and rng.random()<.85) else 'metal'
        O=offset(P,.32)
        for i,q in enumerate(planes):
            C=O
            for j,r in enumerate(planes):
                if j!=i:C=clip(C,(q[0]-r[0],q[1]-r[1]),r[2]-q[2])
                if len(C)<3:break
            C=clean(C)
            if len(C)<3:continue
            gv=np.array(q[:2]);gl=np.hypot(*gv);up=gv/gl;ac=np.array([up[1],-up[0]])
            for t in tess([C]):
                t=ccw(t);face(mt,[(*p,q[0]*p[0]+q[1]*p[1]+q[2]+.12) for p in t],[((p@ac)/3.2,(p@up)/2.6) for p in map(np.array,t)],rc)
        for i in range(len(O)):     # eave thickness
            p,q=O[i],O[(i+1)%len(O)];face('conc',[(*p,zf(p)-.06),(*q,zf(q)-.06),(*q,zf(q)+.12),(*p,zf(p)+.12)],[(0,0),(1,0),(1,.1),(0,.1)],rc*.75)
        if wood:                    # ridge tiles
            ra,rb=(a0+half,a1-half) if hip else (a0,a1)
            if rb-ra>1:box('conc',e*(ra+rb)/2+n*bmid,e,n,(rb-ra)/2,.13,eave+rise+.05,eave+rise+.32,rc*.8)
        stats['pitched']+=1
    else:
        zf=lambda p:top;stats['flat']+=1
        par=.0 if h<5 else (.35 if h<12 else .9);lx,ly=(-.03*h,.2*h) if h>15 else (0,0)
        if not harukas:
            for t in tess(R):t=ccw(t);face('roof',[(*p,top-par) for p in t],[uvph(p[0]+lx,p[1]+ly) for p in t],W3)
    # walls
    pal=PALR if st<=3 else PALA;col=np.array(pal[rng.integers(len(pal))])*rng.uniform(.88,1.04)
    if ryo:col=np.array([1,.98,.94])*rng.uniform(.85,1)
    up_='ryo' if ryo else 'res' if st<=3 and b['use'] not in('401','402') else 'glass' if h>75 and b['use'] in('401','402','403','404') else 'apt' if b['use'] in('411','412','413','414') or (st>3 and rng.random()<.35) else 'off'
    if up_=='glass':col=np.array(W3)
    Bw={'res':2.0,'ryo':1.9,'apt':3.2,'off':3.0,'glass':3.0}[up_];gh=min(3.3,h/st) if st>1 else h;fh=(top-g-gh)/max(st-1,1)
    if harukas:
        gc=np.mean(P,0)
        for z_0,z_1,f0,f1 in((g,g+75,0,1),(g+75,g+190,.0,.80),(g+190,g+300,.0,.60)):
            # stepped silhouette; tiers keep the north side
            lo=min(p[1] for p in P);hi=max(p[1] for p in P);Q=[(gc[0]+(p[0]-gc[0])*(1 if f1==1 else .5+f1*.45),hi-(hi-p[1])*f1) for p in P]
            for i in range(len(Q)):
                p,q=Q[i],Q[(i+1)%len(Q)];l=math.dist(p,q);face('glass',[(*p,z_0),(*q,z_0),(*q,z_1),(*p,z_1)],[(0,z_0/16),(round(l/12)or 1,z_0/16),(round(l/12)or 1,z_1/16),(0,z_1/16)],W3)
            for t in tess([Q]):t=ccw(t);face('conc',[(*p,z_1) for p in t],[(p[0]/6,p[1]/6) for p in t],(.8,.8,.8))
        continue
    o1,o2=int(rng.integers(4))/4,int(rng.integers(2))/2
    for ri,r in enumerate(R):
        if ri and area(r)>0:r=r[::-1]
        for i in range(len(r)):
            p,q=np.array(r[i]),np.array(r[(i+1)%len(r)]);l=float(np.hypot(*(q-p)));d=(q-p)/l;nr=np.array([d[1],-d[0]]);mid=(p+q)/2
            if l<.05:continue
            if l>2.5 and math.hypot(*(mid-NC))<290 and (isroad(*(mid+nr*1.3)) or isroad(*(mid+nr*2.6))):WF.append((p,q,nr,g,g+gh,top if not planes else min(zf(p),zf(q)),up_,b['use'],fh,0))
            bays=max(1,round(l/Bw)) if l>1.1 else l/Bw*.05
            rd_=l>1.6 and (isroad(*(mid+nr*1.3)) or isroad(*(mid+nr*2.6)));blind=l<1.1 or isb(*(mid+nr*.7))
            pts=[(p,0)]
            if planes:       # break wall top at the ridge lines
                ts=[]
                for a in range(len(planes)):
                    for c in range(a):
                        k1,k2=planes[a],planes[c];f=lambda w:(k1[0]-k2[0])*w[0]+(k1[1]-k2[1])*w[1]+k1[2]-k2[2]
                        u,v=f(p),f(q)
                        if u*v<0:ts.append(u/(u-v))
                pts+=[(p+(q-p)*t,t) for t in sorted(ts)]
            pts.append((q,1));zt=[zf(w) for w,_ in pts];split=g+gh
            if st==1 or min(zt)<split+.4:
                m='conc' if blind else('gryo' if ryo and rd_ else 'gres');vs=[(*p,zb),(*q,zb)]+[(*w,z) for (w,_),z in zip(pts[::-1],zt[::-1])];nb=max(1,round(l/7.5))
                face(m,vs,[(0,-.05),(nb,-.05)]+[(t*nb,min((z-g)/max(h,3),.97)) for (_,t),z in zip(pts[::-1],zt[::-1])],col);continue
            mg='conc' if blind else 'gryo' if ryo and rd_ else ('gshop' if b['use'] in('402','401','413','454') else 'gres') if rd_ else 'conc'
            nb=max(.5,round(l/7.5*2)/2) if mg!='gryo' else max(1,round(l/6.5));go=0 if mg=='gryo' else o1
            is3d=bool(rd_ and ryo and l>3)
            if not is3d:face(mg,[(*p,zb),(*q,zb),(*q,split),(*p,split)],[(go,-.03),(go+nb,-.03),(go+nb,.985),(go,.985)],col if mg!='gryo' else W3)
            m='plaster' if is3d else 'conc' if blind and st<=3 else up_;v=lambda z:(z-split)/fh/(4 if m=='glass' else 2)+o2
            u1=bays/4 if m not in('conc','plaster') else l/4
            face(m,[(*p,split),(*q,split)]+[(*w,z) for (w,_),z in zip(pts[::-1],zt[::-1])],[(o1,v(split)),(o1+u1,v(split))]+[(o1+t*u1,v(z)-.004) for (_,t),z in zip(pts[::-1],zt[::-1])],col)
            if not planes and h>5:   # parapet inner face
                pi,qi=p-nr*.18,q-nr*.18;face('conc',[(*p,top),(*q,top),(*qi,top),(*pi,top)],[(0,0),(l/4,0),(l/4,.05),(0,.05)],col*.9);face('conc',[(*qi,top-par),(*pi,top-par),(*pi,top),(*qi,top)],[(0,0),(l/4,0),(l/4,.2),(0,.2)],col*.85)
            if is3d:
                stats['front']+=1;pass
            elif rd_ and not planes and rng.random()<.35 and math.hypot(*(mid-NC))>290 and b['use'] in('402','413') and h>6:   # vertical blank sign
                c0=p+d*.6+nr*.5;zz=split+.4;box('lamp' if rng.random()<.5 else 'metal',c0,nr,d,.38,.1,zz,min(zz+rng.uniform(1.5,4),top-.3),PALA[rng.integers(6)],bot=True)
            if not rd_ and not blind and rng.random()<.3:acunit(*(mid+nr*.4),g,d,nr)
    if not pitched and ar>45 and h>5:
        ins=lambda a,c:(e*(am+a*(a1-a0)/2)+n*(bmid+c*(b1-b0)/2));zr=top-par
        if st>=3:
            c=ins(rng.uniform(-.45,.45),rng.uniform(-.3,.3));
            if isb(*c):box('conc',c,e,n,min(2.2,L1*.18),min(1.7,L2*.2),zr,zr+2.6,col*.95)
        for _ in range(min(int(ar/70)+1,12)):
            c=ins(rng.uniform(-.65,.65),rng.uniform(-.6,.6))
            if isb(*c):acunit(*c,zr,e,n)
        if st>=5:
            c=ins(rng.uniform(-.4,.4),.2)
            if isb(*c):box('metal',c,e,n,1.2,.9,zr+.5,zr+2.4,(.86,.85,.78))
print('buildings',stats,round(time.time()-t0,1),'s')
near=lambda *a:False;path=[]
# --- poles and wires along road edges near the core
poles=[]
for r in S['road']:
    P=r['rings'][0]
    if min(math.hypot(p[0],p[1]) for p in P)>330:continue
    for i in range(len(P)):
        p,q=np.array(P[i]),np.array(P[(i+1)%len(P)]);l=np.hypot(*(q-p))
        if l<9:continue
        for f in np.arange(4,l,27):
            w=p+(q-p)*f/l
            if isb(*w) or near(*w,11) or any((w[0]-o[0])**2+(w[1]-o[1])**2<19**2 for o in poles):continue
            d=(q-p)/l;poles.append((float(w[0]),float(w[1]),float(d[0]),float(d[1])))
for x,y,dx,dy in poles:
    g=gz(x,y);box('conc',(x,y),(1,0),(0,1),.13,.13,g,g+9.5,(.72,.71,.68));box('metal',(x,y),(dy,-dx),(dx,dy),.9,.05,g+8.7,g+8.82,(.6,.6,.6));box('metal',(x,y),(dy,-dx),(dx,dy),.7,.05,g+7.7,g+7.8,(.6,.6,.6))
    if rng.random()<.4:box('metal',(x+dy*.35,y-dx*.35),(1,0),(0,1),.26,.26,g+6.6,g+7.5,(.62,.63,.62))
nw=0
for i,a in enumerate(poles):
    c=[(math.hypot(a[0]-b[0],a[1]-b[1]),j) for j,b in enumerate(poles) if j>i and math.hypot(a[0]-b[0],a[1]-b[1])<38 and abs((b[0]-a[0])*a[2]+(b[1]-a[1])*a[3])>.93*math.hypot(a[0]-b[0],a[1]-b[1])]
    for dist,j in sorted(c)[:2]:
        b=poles[j];nw+=1;za,zb_=gz(a[0],a[1]),gz(b[0],b[1])
        for off,hh in((-.7,8.8),(0,8.8),(.7,8.8),(-.5,7.8),(.5,7.8),(0,6.2)):
            pp=[]
            for t in np.linspace(0,1,6):pp.append((a[0]+(b[0]-a[0])*t+a[3]*off,a[1]+(b[1]-a[1])*t-a[2]*off,za+(zb_-za)*t+hh-.5*4*t*(1-t)))
            for u,v in zip(pp,pp[1:]):w=.018 if hh>7 else .035;face('wire',[(u[0],u[1],u[2]-w),(v[0],v[1],v[2]-w),(v[0],v[1],v[2]+w),(u[0],u[1],u[2]+w)],[(0,0)]*4,W3)
print('poles',len(poles),'spans',nw)
# --- vegetation from green pixels, off buildings and roads
gr=(ph[...,1]-np.maximum(ph[...,0],ph[...,2]))>.012;ys,xs=np.nonzero(gr&~bmask&~road&(ph.mean(-1)<.42));o=rng.permutation(len(ys));cell=set();trees=[]
incem=lambda x,y:False
for i in o:
    y,x=ys[i],xs[i];
    if gr[max(y-6,0):y+7,max(x-6,0):x+7].mean()<.55:continue
    wx,wy=X0+x/K,Y1-y/K;c=(int(wx//4.2),int(wy//4.2))
    if c in cell or near(wx,wy,10):continue
    if incem(wx,wy) and rng.random()<.8:continue
    if today.skip_tree(wx,wy):continue
    cell.add(c);trees.append((wx,wy))
    if len(trees)>=2600:break
import bmesh
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);iv=np.array([v.co[:] for v in bm.verts]);jf=[[v.index for v in f.verts] for f in bm.faces];bm.free()
def blob(x,y,z,r,col,sq=.85):
    v=iv*(1+.22*np.sin(iv@rng.normal(0,3,3)+rng.uniform(0,6))+.13*np.sin(iv@rng.normal(0,6,3)))[:,None]*np.array([r,r,r*sq])+np.array([x,y,z]);U=np.stack([v[:,0]+v[:,2]*.5,v[:,1]+v[:,2]*.7],1)/2.2
    for f in jf:face('leaf',[tuple(v[k]) for k in f],[tuple(U[k]) for k in f],col)
from kit import tree
for x,y in trees:
    g=gz(x,y)
    if math.hypot(x-NC[0],y-NC[1])<235:tree(x,y,g,rng.uniform(4.2,6.6));continue
    r=rng.uniform(1.5,2.9);c=np.array([.17,.25,.09])*rng.uniform(.7,1.25)+np.array([rng.uniform(0,.05),0,0]);box('wood',(x,y),(1,0),(0,1),.14,.14,g-.2,g+r*1.2,W3,top=False);blob(x,y,g+r*1.55,r,c)
    if r>2.2:blob(x+rng.uniform(-1,1)*r*.6,y+rng.uniform(-1,1)*r*.6,g+r*1.15,r*.7,c*.9)
# --- terrain
Gh,Gw=dem.shape;gx=np.linspace(X0,X1,Gw);gy=np.linspace(Y1,Y0,Gh);
for i in range(0,Gh-1):
    for j in range(0,Gw-1):
        q=[(i+1,j),(i+1,j+1),(i,j+1),(i,j)];face('ground',[(gx[b],gy[a],dem[a,b]) for a,b in q],[(b/(Gw-1),1-a/(Gh-1)) for a,b in q],W3)
STL=[]                                                             # street lamps on the old main streets (positions estimated)
for a0,b0,a1,b1 in((-40,0,230,3),(0,8,-1,165),(0,-8,2,-190),(87,8,86,165),(87,-8,89,-190),(174,8,173,165),(174,-8,176,-190)):
    p,q=np.array(plan.W(a0,b0)),np.array(plan.W(a1,b1));l=np.hypot(*(q-p));d=(q-p)/l;n=np.array([-d[1],d[0]])
    for i in range(int(l/19)):
        c=p+d*(9+i*19);s_=1 if i%2 else -1;o=next((o for o in(5.4,4.8,4.2,3.6,3.,2.4) if isroad(*(c+n*s_*o)) and not isb(*(c+n*s_*(o+.3)))),None)
        if o is None:continue
        x,y=c+n*s_*o;g=gz(x,y);box('metal',(x,y),(1,0),(0,1),.06,.06,g,g+5.4,(.35,.34,.33));box('metal',(x-n[0]*s_*.5,y-n[1]*s_*.5),n,d,.55,.05,g+5.4,g+5.48,(.35,.34,.33));box('lamp',(x-n[0]*s_*.9,y-n[1]*s_*.9),n,d,.26,.12,g+5.28,g+5.4,W3,bot=True);STL.append([float(x-n[0]*s_*.9),float(y-n[1]*s_*.9),g,0,0])
# night ground glow map
gl=np.zeros((953,1024),np.float32);gs=1024/(X1-X0);gc=np.zeros((953,1024,3),np.float32)
def spot(x,y,R,col):
    px,py=(x-X0)*gs,(Y1-y)*gs;r=int(R*gs*2.5)+1;a,b=int(py),int(px);y0,y1,x0,x1=max(a-r,0),min(a+r,953),max(b-r,0),min(b+r,1024)
    if y1<=y0 or x1<=x0:return
    yy,xx=np.mgrid[y0:y1,x0:x1];gc[y0:y1,x0:x1]+=(np.exp(-((xx+.5-px)**2+(yy+.5-py)**2)/(2*(R*gs/1.6)**2)))[...,None]*np.array(col,np.float32)
for f in fronts:spot(f[0],f[1],4.2,(.95,.50,.20))
for p in poles[::2]:spot(p[0],p[1],7,(.26,.27,.25))
for p in STL:spot(p[0],p[1],8,(.55,.46,.34))
for x_,y_ in(today.b_(9.4,7),today.b_(15,6.5),today.J.P(0,1,0)[:2],today.J.P(0,7.5,0)[:2]):spot(x_,y_,7,(.60,.40,.22))
for r in S['road']:
    P=r['rings'][0];c=np.mean(P,0)
    if math.hypot(*c)>330:spot(c[0],c[1],9,(.34,.28,.19))
im=(np.clip(1-np.exp(-gc),0,1)*255).astype(np.uint8);oo=oiio.ImageOutput.create(A+'/tex/glow_now.jpg');sp=oiio.ImageSpec(1024,953,3,'uint8');sp.attribute('CompressionQuality',90);oo.open(A+'/tex/glow_now.jpg',sp);oo.write_image(np.ascontiguousarray(im));oo.close()
_c=[(plan.math.hypot(a+146,b+45),*plan.W(a,b)) for a in np.arange(-156,-132,.5) for b in np.arange(-60,-34,.5)]
_ok=lambda x,y:isroad(x,y) and not isb(x,y) and any(not isroad(x+1.5*plan.math.cos(t),y+1.5*plan.math.sin(t)) for t in np.arange(0,6.2,.5)) and all(not isb(x+.8*plan.math.cos(t),y+.8*plan.math.sin(t)) for t in np.arange(0,6.2,.8))
_,wx,wy=min(c for c in _c if _ok(c[1],c[2]));print('willow',plan.L(wx,wy));WIL=[wx,wy]
plan.willow(face,wx,wy,gz(wx,wy),5.2,np.random.default_rng(4))      # Mikaeri-yanagi: position approximate
free=lambda x,y:not any(isb(x+a,y+b) for a,b in((0,0),(.5,0),(-.5,0),(0,.5),(0,-.5)))
today.streets();today.zebra();today.fronts(WF,free);today.willow_corner(wx,wy);today.gateposts(free);today.jinja();today.benten();print('today',round(time.time()-t0,1),'s')
SOL=(bmask&~road).copy();h_,w_=SOL.shape
for b in S['bldg']:                                           # the boxes that were replaced no longer block the way
    if b['id'] in today.DROP:
        P=b['rings'][0];xs,ys=zip(*P);i1,j0=pix(min(xs)-1,min(ys)-1);i0,j1=pix(max(xs)+1,max(ys)+1);YY,XX=np.mgrid[i0:i1,j0:j1];wx_,wy_=X0+(XX+.5)/K,Y1-(YY+.5)/K;m=np.array([[today.inside([tuple(p) for p in offset(P if area(P)>0 else P[::-1],.5)],wx_[a,c],wy_[a,c]) for c in range(m_)] for m_ in(XX.shape[1],) for a in range(XX.shape[0])]);SOL[i0:i1,j0:j1]&=~m
for x,y,rd in today.SOLID:
    i0,j0=pix(x-rd,y+rd);i1,j1=pix(x+rd,y-rd);YY,XX=np.mgrid[i0:i1+1,j0:j1+1];SOL[i0:i1+1,j0:j1+1]|=np.hypot(X0+(XX+.5)/K-x,Y1-(YY+.5)/K-y)<rd
so=SOL[::2,::2];plan.save_mask(so,A+'/tex/solid_now.png');np.array(dem*100,np.int16).tofile(A+'/now_h.bin');ppl,posed=today.people(so,None,None,None)
lamps=[[p[0],p[1],gz(p[0],p[1]),0,0] for p in poles]+STL+[[float(a),float(b),float(c),0,0,1] for a,b,c in today.LAMP]
lab=lambda p,h:[round(float(p[0]),2),round(float(p[1]),2),round(gz(*p)+h,2)]
json.dump(dict(fronts=[],lamps=lamps,stats=stats,shrine=lab(today.J.P(0,-3,0)[:2],8),benten=lab(today.b_(9.4,10.5),8),willow=WIL,people=ppl,
  views=dict(shrine=[today.J.P(.5,15.5,0)[:2],today.J.P(0,-3,gz(*today.JO)+3.0)],benten=[[float(v) for v in today.b_(8.75,3.5)],[*map(float,today.b_(9.35,10.5)),gz(*today.b_(9.4,10.5))+3.0]]),
  h=[dem.shape[1],dem.shape[0]],m=[1/(X1-X0),0,-X0/(X1-X0),0,-1/(Y1-Y0),Y1/(Y1-Y0)]),open(A+'/now.json','w'))
# --- to Blender

export(M,'now',posed,'figures_now')
