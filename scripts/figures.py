"""People as implicit solids meshed with surface nets: heads, hands, hair and draped cloth. Usage: -- part/parts. Output data/figures/NN.npz
Facing +y, feet at the origin, metres. The wearer's left is -x. All adults, all invented."""
import sys,os,math,time;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import numpy as np,bpy
import people as pp
from people import B
OUT=os.path.abspath(H+'/../data/figures');t0=time.time();F4=np.float32
# ---------- solids
def ell(p,c,r):
    q=[(p[i]-c[i]) for i in range(3)];a=np.sqrt(sum((q[i]/r[i])**2 for i in range(3)))+1e-9;b=np.sqrt(sum((q[i]/r[i]**2)**2 for i in range(3)))+1e-9;return a*(a-1)/b
def cap(p,a,b,r0,r1=None):
    r1=r0 if r1 is None else r1;a,b=np.array(a,float),np.array(b,float);d=b-a;t=np.clip(sum((p[i]-a[i])*d[i] for i in range(3))/(d@d+1e-12),0,1);return np.sqrt(sum((p[i]-a[i]-d[i]*t)**2 for i in range(3)))-(r0+(r1-r0)*t)
def rbox(p,c,h,r,A=None):
    q=[p[i]-c[i] for i in range(3)]
    if A is not None:q=[sum(A[i][j]*q[j] for j in range(3)) for i in range(3)]
    q=[np.abs(q[i])-h[i]+r for i in range(3)];return np.sqrt(sum(np.maximum(x,0)**2 for x in q))+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-r
def U(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def D(a,b,k):return -U(-a,b,k)
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def nets(fn,lo,hi,h):
    """surface nets, then the vertices are pulled onto the surface"""
    n=[int((hi[i]-lo[i])/h)+2 for i in range(3)];ax=[np.arange(n[i],dtype=F4)*h+lo[i] for i in range(3)];G=np.meshgrid(*ax,indexing='ij',sparse=True);f=np.broadcast_to(fn(G),n).astype(F4);s=f<0
    ac=np.zeros([k-1 for k in n]);P=np.zeros([k-1 for k in n]+[3],F4)
    for a in range(3):
        b,c=[i for i in range(3) if i!=a];i0=[slice(None)]*3;i1=[slice(None)]*3;i0[a]=slice(0,-1);i1[a]=slice(1,None);x=s[tuple(i0)]!=s[tuple(i1)];w=np.where(x,f[tuple(i0)]/(f[tuple(i0)]-f[tuple(i1)]+1e-12),0)
        for db in(0,1):
            for dc in(0,1):
                q=[slice(None)]*3;q[b]=slice(db,n[b]-1+db);q[c]=slice(dc,n[c]-1+dc);X=x[tuple(q)];ac+=X;P[...,a]+=np.where(X,w[tuple(q)],0);P[...,b]+=X*db;P[...,c]+=X*dc
    on=ac>0;idx=-np.ones(on.shape,int);idx[on]=np.arange(on.sum());ijk=np.argwhere(on);V=(P[on]/ac[on][:,None]+ijk)*h+np.array(lo);Q=[]
    for a in range(3):
        b,c=(a+1)%3,(a+2)%3;i0=[slice(None)]*3;i1=[slice(None)]*3;i0[a]=slice(0,-1);i1[a]=slice(1,None);x=np.argwhere(s[tuple(i0)]!=s[tuple(i1)]);x=x[(x[:,b]>0)&(x[:,c]>0)&(x[:,b]<n[b]-1)&(x[:,c]<n[c]-1)]
        if not len(x):continue
        e=np.eye(3,dtype=int);g=lambda db,dc:idx[tuple((x-e[b]*db-e[c]*dc).T)];q=np.stack([g(1,1),g(0,1),g(0,0),g(1,0)],1);fl=~s[tuple(x.T)];q[fl]=q[fl][:,::-1];Q.append(q)
    Q=np.concatenate(Q);Q=Q[(Q>=0).all(1)]
    for _ in range(3):
        e=h*.25;p=[V[:,i] for i in range(3)];v=fn(p);g=np.stack([(fn([p[j]+(e if j==i else 0) for j in range(3)])-fn([p[j]-(e if j==i else 0) for j in range(3)]))/(2*e) for i in range(3)],1);V=V-np.clip(v/((g*g).sum(1)+1e-4),-h*.5,h*.5)[:,None]*g
    return V,Q
class Fig:
    def __init__(s):s.parts=[];s.raw=[];s.code=(0.,0.)      # code: rig value(s) of what is added next, see pose.py
    def add(s,V,Q,m,col,uv,hi,lo):s.parts.append((np.asarray(V,float),Q,m,col,uv,hi,lo,s.code(np.asarray(V,float)) if callable(s.code) else np.tile(np.array(s.code,F4),(len(V),1))))
def cyl_uv(V,Q,cx=0,cy=0,s=3.3,r=.165):
    t=np.arctan2(V[:,0]-cx,-(V[:,1]-cy))*0+np.arctan2(V[:,0]-cx,V[:,1]-cy);u=t[Q];w=u.max(1)-u.min(1)>math.pi;u[w]=np.where(u[w]<0,u[w]+2*math.pi,u[w]);return np.stack([u*r*s,V[:,2][Q]*s],2)
def pl_uv(V,Q,s=3.3):return np.stack([(V[:,1]+V[:,0]*.35)[Q]*s,V[:,2][Q]*s],2)
# ---------- head, origin between the eyes
CELLW,CELLH=.17,.225
def head_fn(o):
    m=o['man'];j,w,n=o['jaw'],o['wide'],o['nose'];nz=0 if m else .0035;ns=1. if m else .86
    def f(p):
        x,y,z=p;ax=np.abs(x);q=(ax,y,z)
        d=ell(p,(0,-.016,.042),(.0735*w,.092,.076));d=U(d,ell(p,(0,.020,-.026),((.0600 if m else .0575)*w,.066,.080)),.030);d=U(d,ell(p,(0,.024,-.072),((.0455 if m else .0385)*j,.050,.038 if m else .036)),.026);d=U(d,ell(p,(0,.0655,-.0955 if m else -.0965),((.0155 if m else .0125)*j,.014 if m else .0128,.0125 if m else .0115)),.020)
        d=U(d,ell(q,(.042*w,.050,-.022 if m else -.030),(.020 if m else .017,.019 if m else .0165,.016 if m else .024)),.020 if m else .026);d=U(d,ell(q,(.027,.0745,.0185),(.024,.0080 if m else .0040,.008)),.016)
        d=D(d,ell(q,(.0312,.0935 if m else .0950,.001),(.0165,.0125,.0095 if m else .0088)),.010 if m else .012);d=U(d,ell(q,(.0312,.0665,.0),(.0145,.0145,.0118)),.0035)
        # lids: a soft roll above the painted eye
        d=U(d,cap(q,(.0195,.0785,.0050),(.0430,.0725,.0052),.0022),.005);d=U(d,cap(q,(.0215,.0772,-.0052),(.0410,.0725,-.0045),.0014),.005)
        d=U(d,cap(p,(0,.0790,.0100),(0,.0935+n,-.0290+nz),.0060*ns,.0080*ns),.010);d=U(d,ell(p,(0,.0965+n,-.0335+nz),(.0092*ns,.0088*ns,.0078*ns)),.006);d=U(d,ell(q,(.0105*ns,.0875+n*.6,-.0372+nz*.7),(.0064*ns,.0082,.0058*ns)),.0045);d=D(d,ell(q,(.0062,.0930+n*.6,-.0425),(.0034,.0050,.0022)),.002)
        d=U(d,ell(p,(0,.0610,-.0645),(.0310,.0235,.0230)),.016);d=U(d,ell(p,(0,.0820,-.0612),(.0200,.0072,.0042)),.0045);d=U(d,ell(p,(0,.0808,-.0688),(.0168,.0078,.0050)),.0045);d=D(d,ell(p,(0,.0925,-.0647),(.0225,.0080,.0009)),.0022);d=D(d,ell(p,(0,.0900,-.0510),(.0030,.0050,.0070)),.004);d=D(d,ell(p,(0,.0890,-.0800),(.0130,.0070,.0040)),.007)
        e=ell((ax-.10*(y+.01),y+.16*z,z),(.0725*w,-.008,-.012),(.0060,.0150,.0265));e=D(e,ell((ax-.10*(y+.01),y,z),(.0795*w,-.002,-.008),(.0060,.0088,.0155)),.004);d=U(d,e,.006)
        nk=.050 if m else .041;d=U(d,cap(p,(0,-.022,-.075),(0,-.034,-.190),nk,nk*1.12),.022);return d
    return f
def face_uv(V,Q,c):
    x=np.where(V[:,1]<.012,np.sign(V[:,0]+1e-9)*.0815,V[:,0]);x=np.clip(x,-.0815,.0815);z=np.clip(V[:,2],-.119,.094);u=(c%4+(x+.085)/CELLW)/4;v=1-(c//4+(.10-z)/CELLH)/2;return np.stack([u[Q],v[Q]],2)
def hair_fn(kind,w):
    shell=lambda p,g:ell(p,(0,-.018,.042),(.0735*w+g,.092+g,.076+g))
    def man(p):
        x,y,z=p;ax=np.abs(x);d=shell(p,.0075);line=.030-.55*(y+.010)-.10*ax                          # shaved crown, hair kept at the sides and back
        crown=np.maximum(ax-(.046+.25*np.maximum(-y-.02,0)),np.maximum(.052-z,-(y+.082)));d=np.maximum(d,-crown);d=np.maximum(d,y-.032-.18*(z-.02));d=np.maximum(d,-(z+.060-.30*np.maximum(y+.02,0)*2.2));d=np.maximum(d,-ell((ax,y,z),(.078*w,.000,-.012),(.018,.021,.034)))
        k=cap(p,(0,-.092,.098),(0,-.110,.122),.0125,.0110);k=U(k,cap(p,(0,-.110,.124),(0,-.030,.136),.0110,.0135),.006);return np.minimum(U(d,cap(p,(0,-.080,.070),(0,-.094,.100),.024,.012),.018),k)
    def fem(big):
        def f(p):
            x,y,z=p;ax=np.abs(x);q=(ax,y,z);k=1.22 if big else 1.
            d=shell(p,.007);d=np.maximum(d,y-.045+.55*np.maximum(.045-z,0)*0);face=np.maximum(np.maximum(ax-.060*w,z-.066+5.5*x*x),-(y-.000));d=np.maximum(d,-face);d=np.maximum(d,-(z+.050))
            d=U(d,ell(p,(0,.022,.094),(.046,.050,.032*k)),.014);wing=ell(q,(.076*k,-.012,.030),(.030*k,.062,.046));d=U(d,wing,.012);d=U(d,ell(p,(0,-.105,-.012),(.044,.046,.050)),.020)
            t=ell(p,(0,-.050,.142),(.046*k,.060,.024*k));t=U(t,ell(q,(.034*k,-.072,.140),(.026,.040,.026*k)),.010);d=np.minimum(U(d,cap(p,(0,-.045,.100),(0,-.048,.128),.026,.022),.014),t);return d
        return f
    def hyogo(p):                                          # yokohyogo: the topknot opened sideways like a butterfly's wings
        x,y,z=p;ax=np.abs(x);q=(ax,y,z);d=shell(p,.007);face=np.maximum(np.maximum(ax-.060*w,z-.066+5.5*x*x),-(y-.000));d=np.maximum(d,-face);d=np.maximum(d,-(z+.050))
        d=U(d,ell(p,(0,.024,.098),(.052,.050,.040)),.014);d=U(d,ell(q,(.086,-.012,.030),(.040,.066,.050)),.012);d=U(d,ell(p,(0,-.108,-.012),(.050,.050,.056)),.020)
        a=ax-.082;b_=z-.172;c_,s_=math.cos(.42),math.sin(.42);e=ell((a*c_+b_*s_,y+.058+.10*ax*ax,-a*s_+b_*c_),(0,0,0),(.098,.030,.052));e=D(e,ell((a*c_+b_*s_-.018,y+.058+.10*ax*ax-.030,-a*s_+b_*c_),(0,0,0),(.056,.020,.022)),.012)
        return np.minimum(U(d,cap(p,(0,-.050,.100),(0,-.056,.160),.028,.024),.014),e)
    return man if kind=='man' else hyogo if kind=='oiran' else fem(False)
def head(F,M_,o):
    """M_: 4x4 placement of the head"""
    c=o['cell'];V,Q=nets(head_fn(o),(-.095,-.125,-.185),(.095,.118,.125),.0030);tr=lambda V:V@M_[:3,:3].T+M_[:3,3];F.add(tr(V),Q,'face',(1,1,1),face_uv(V,Q,c),5200,330)
    V,Q=nets(hair_fn(o['hair'],o['wide']),(-.150,-.170,-.085) if o['hair']!='oiran' else (-.205,-.175,-.085),(.150,.085,.200) if o['hair']!='oiran' else (.205,.095,.285),.0042);g=np.arctan2(V[:,0],V[:,2]-.02)
    uv=np.stack([np.where(np.abs(V[:,0])>.045,V[:,2],V[:,0])*5,(V[:,1])*2.2],1)[Q];F.add(tr(V),Q,'hair',o.get('hc',(1,1,1)),uv,2400,240)
    b=B();Y=(.80,.62,.30)
    if o['hair']=='woman':b.rod((-.085,-.055,.128),(.085,-.055,.128),.0045,Y);b.slab([(-.030,.018,.122),(.030,.018,.122),(.022,.012,.142),(-.022,.012,.142)],.005,(.46,.20,.08));b.rod((.055,.012,.105),(.105,.018,.128),.003,Y);b.ball(.105,.018,.128,.008,.008,.008,(.66,.12,.10),n=8,k=5)
    if o['hair']=='oiran':                                 # two large tortoiseshell combs, a long kogai, pins eight in front and eight behind
        K1,K2,K3=(.66,.36,.085),(.50,.23,.045),(.80,.50,.16)
        for y,z,w_,h_ in((.046,.118,.072,.050),(.016,.138,.078,.056)):
            A=[(-math.cos(t)*w_,y-.25*h_*math.sin(t),z+h_*math.sin(t)) for t in np.linspace(0,math.pi,13)];b.slab(A,.007,K1);b.slab([(x_*.80,y_+.0045,z+(z_-z)*.42) for x_,y_,z_ in A],.003,K2)
        b.rod((-.215,-.030,.128),(.215,-.030,.128),.0068,K1,n=8)
        for s in(-1,1):b.slab([(s*.205,-.030,.118),(s*.240,-.030,.116),(s*.240,-.030,.140),(s*.205,-.030,.138)],.009,K3)
        for i in range(4):
            for s in(-1,1):
                for p_,q_ in(((s*.050,.040,.098+i*.006),(s*(.196-.016*i),.088,.070+i*.040)),((s*.060,-.085,.105+i*.008),(s*(.232-.018*i),-.098,.085+i*.046))):
                    p_,q_=np.array(p_),np.array(q_);t=(q_-p_)/np.linalg.norm(q_-p_);n_=np.cross(t,(0,1,0));n_/=np.linalg.norm(n_);b.rod(p_,q_,.0034,K1,n=6);b.slab([q_-n_*.004,q_+t*.012-n_*.010,q_+t*.030-n_*.008,q_+t*.036,q_+t*.030+n_*.008,q_+t*.012+n_*.010,q_+n_*.004],.005,K3)
        for a in range(6):                                  # gold cord tied in a chrysanthemum knot behind
            c0=np.array((0,-.166,.020));C=[c0+np.array((math.cos(a*math.pi/3)*.021+math.cos(t)*.012,-.004,math.sin(a*math.pi/3)*.021+math.sin(t)*.012)) for t in np.linspace(0,2*math.pi,7)];[b.rod(C[k],C[k+1],.0026,(.86,.62,.20)) for k in range(6)]
        for s in(-1,1):b.rod((s*.006,-.168,.0),(s*.020,-.172,-.085),.0036,(.86,.62,.20))
    if o['hair']=='man':b.rod((0,-.096,.104),(0,-.099,.109),.0150,(.86,.84,.78),n=10)
    if o.get('scarf'):
        V,Q=nets(lambda p:np.maximum(np.maximum(U(ell(p,(0,-.016,.044),(.089,.106,.092)),cap(p,(0,-.01,-.06),(0,-.02,-.10),.074,.070),.03)-.002*np.sin(p[0]*150+p[2]*90),-U(ell(p,(0,.075,-.006),(.060,.075,.072)),ell(p,(0,.05,-.01),(.05,.05,.06)),.01)),-(p[2]+.115)),(-.12,-.15,-.13),(.12,.12,.16),.005);F.add(tr(V),Q,'kimA',(.62,.66,.70),pl_uv(V,Q),1400,160)
    if b.f:F.solid([(m,[tuple(np.array(q)@M_[:3,:3].T+M_[:3,3]) for q in P],c) for m,P,c in b.f])
Fig.solid=lambda s,f,code=None:s.raw.extend([(*q,code or (s.code if not callable(s.code) else (0.,0.))) for q in f])
def hand(F,at,fwd,up,side,grip,cell,sz=1.):
    """wrist at `at`, fingers along fwd, back of the hand towards up; side +1 = right hand (+x)"""
    f=np.array(fwd,float);f/=np.linalg.norm(f);u=np.array(up,float);u-=f*(u@f);u/=np.linalg.norm(u);r=np.cross(f,u)*side
    def fn(p):
        x,y,z=p;d=rbox(p,(0,.043,0),(.037,.046,.0135),.013);d=U(d,cap(p,(0,-.05,0),(0,.01,0),.024,.022),.014)
        for i,(a,l) in enumerate(((-.0275,.066),(-.0095,.075),(.0090,.071),(.0265,.056))):
            t=(.35+.10*i,.55) if not grip else (1.35,1.55);q=np.array((a,.084,0));e=q+l*.55*np.array((a*.8,math.cos(t[0]),-math.sin(t[0])));g=e+l*.50*np.array((0,math.cos(t[0]+t[1]),-math.sin(t[0]+t[1])));d=U(d,cap(p,q-(0,.012,0),e,.0084,.0078),.005);d=U(d,cap(p,e,g,.0078,.0062),.003)
        e=np.array((-.047,.050,-.018)) if not grip else np.array((-.040,.055,-.028));g=e+np.array((-.004,.034,-.010) if not grip else (.026,.022,-.012));d=U(d,cap(p,(-.022,.018,-.004),e,.0125,.0098),.010);d=U(d,cap(p,e,g,.0095,.0075),.004);return d
    V,Q=nets(fn,(-.075,-.055,-.085),(.060,.175,.035),.0036);R=np.stack([r,f,u],1);V=V*sz@R.T+np.array(at);uv=np.zeros((*Q.shape,2));uv[...]=((cell%4+.985)/4,1-(cell//4+.985)/2);F.add(V,Q if side>0 else Q[:,::-1],'face',(.97,.95,.94),uv,1300,60)
# ---------- cloth
def prof(K):
    K=np.array(K,float);return lambda z:[np.interp(z,K[:,0],K[:,i]).astype(F4) for i in range(1,K.shape[1])]
def drape(P,r,n=5,amp=.010,step=True,z0=.05,zt=1.34,wz=(.94,1.10),pleat=None,thick=0.):
    """tube with a changing oval section, gathered folds that die out at waist and shoulder, and the front overlap"""
    ph=r.uniform(0,6.28,8);sl=r.uniform(-2.2,2.2,8);fr=np.array([3,5,7,9,11,13,4,6][:8])
    def f(p):
        x,y,z=p;rx,ry,cy=P(z);t=np.arctan2(x,(y-cy)*1.15);k=np.sqrt((x/rx)**2+(np.abs(y-cy)/ry)**2)+1e-6;d=(k-1)*np.minimum(rx,ry)*.96
        low=ss(wz[0]-.02,wz[0]-.45,z);mid=np.exp(-((z-(wz[1]+.10))/.09)**2);s=0
        for i in range(n):s=s+np.sin(fr[i]*t+ph[i]+sl[i]*z*2.4+.5*np.sin(z*7+ph[i-1]))/(1+.10*fr[i])
        d=d-amp*(low*.62*s/1.6+mid*.16*np.sin(9*t+z*46+ph[1])*np.sin(3*t+ph[2]))
        d=d-.0018*low*np.sin(5*t+z*30+ph[3])*np.sin(z*11+ph[4])                                 # drag creases
        if pleat:s=((t*pleat/6.283)%1);d=d-.016*ss(wz[0],wz[0]-.18,z)*(np.abs(s*2-1)-.5)*2
        if step:e=.060-.10*ss(.9,.1,z);d=d-.0075*ss(-.006,.004,e-x)*(y>cy)*ss(1.30,1.10,z)
        d=np.maximum(d,z0-z);d=np.maximum(d,z-zt);return d-thick
    return f
def sleeve(r,sh,el,wr,drop,rad=.058,th=.018,cut=True):
    sh,el,wr=map(lambda v:np.array(v,float),(sh,el,wr));ph=r.uniform(0,6.28,5);a=el+(wr-el)*.93;ax=(a-el)/np.linalg.norm(a-el)
    dn=np.array((0,0,-1.));dn=dn-ax*(dn@ax)*.65;dn/=np.linalg.norm(dn);nr=np.cross(ax,dn);nr/=np.linalg.norm(nr)
    def f(p):
        d=U(cap(p,sh,el,rad*.98,rad*.98),cap(p,el,a,rad,rad*.86),.05);q=[p[i]-el[i] for i in range(3)];s=sum(q[i]*ax[i] for i in range(3));w=sum(q[i]*dn[i] for i in range(3));n=sum(q[i]*nr[i] for i in range(3));L=np.linalg.norm(a-el)
        n=n-.012*np.sin(s*38+w*9+ph[0])*ss(0,drop,w)-.006*np.sin(w*30-s*22+ph[1]);u=np.abs(s-L*.47)-(L*.53);v=np.abs(w-drop*.5)-drop*.5;b=np.sqrt(np.maximum(u+.02,0)**2+np.maximum(v+.02,0)**2)-.02+np.minimum(np.maximum(u,v)+.02,0);b=np.maximum(b,np.abs(n)-th);d=U(d,b,.045)
        t=sum((p[i]-sh[i])*(el-sh)[i] for i in range(3))/((el-sh)@(el-sh));d=d-.0030*np.sin(t*11+ph[2]+n*46+w*20)*np.exp(-((t-.8)/.45)**2)-.0032*np.sin((s*.7+w*.8)*44+ph[3])*np.exp(-(s/.10)**2)
        if cut:d=np.maximum(d,s-L);d=D(d,cap(p,a-ax*.05,a+ax*.08,rad*.62),.006)
        return d
    lo=np.minimum(np.minimum(sh,el),np.minimum(wr,a+dn*drop))-.10;hi=np.maximum(np.maximum(sh,el),np.maximum(wr,a+dn*drop))+.10;return f,lo,hi
def band(pts,w,th,twist=None):
    """flat collar strip along a path; its width lies along the body"""
    pts=[np.array(q,float) for q in pts]
    def f(p):
        d=None
        for a,b in zip(pts,pts[1:]):c=cap(p,a,b,th);d=c if d is None else U(d,c,.010)
        return d
    return f
# ---------- one person
KM=[(.115,.135,.185),(.21,.21,.205),(.27,.195,.13),(.15,.19,.13),(.34,.29,.21),(.23,.12,.095),(.105,.10,.095),(.29,.285,.255)]
KW=[(.46,.13,.14),(.26,.16,.26),(.20,.29,.18),(.16,.26,.22),(.48,.20,.11),(.38,.19,.27),(.42,.32,.10),(.125,.165,.27)]
OB=[(.52,.40,.17),(.10,.095,.12),(.46,.12,.09),(.58,.53,.42),(.13,.24,.19)]
ARM=dict(down=((.208,-.018,1.040),(.222,.060,.812)),fold=((.212,.0,1.055),(.055,.178,.985)),carry=((.222,.035,1.060),(.165,.265,1.035)),pole=((.225,.055,1.075),(.150,.262,1.075)),shoulder=((.262,.075,1.135),(.165,.235,1.335)),lap=((.215,.015,1.050),(.075,.200,.905)),chest=((.215,.02,1.05),(.045,.165,1.085)),umb=((.215,.09,1.10),(.045,.325,1.16)))
def person(seed,kind,pose='stand',arms=('down','down'),prop=None,col=None,goods=None,tall=0.,haori=None,cell=None,pat=None):
    r=np.random.default_rng(seed);F=Fig();fem=kind in('woman','shinzo','oiran');big=kind=='oiran';m=not fem;W=.93 if fem else 1.;S=(.955 if fem else 1.0)*r.uniform(.975,1.035)
    c=np.array(col if col else (KW if fem else KM)[r.integers(8)])*r.uniform(.9,1.15);obi=np.array(OB[r.integers(5)] if fem else [(.30,.25,.16),(.10,.095,.12),(.24,.085,.065),(.40,.37,.30),(.11,.16,.15)][r.integers(5)]);pat=pat or r.choice(['kimA','kimB','kimC','kimD','kimE'] if m else ['kimA','kimD','kimE','kimF','kimF']);cell=cell if cell is not None else int(r.integers(0,4) if m else 6+r.integers(2) if kind!='woman' else 4+r.integers(2))
    sway=r.uniform(-.018,.018);dz=0. if pose=='stand' else -.565 if pose=='floor' else -.315                                    # seated: the trunk is lowered
    hw=.21 if big else .180 if fem else .172
    if pose=='stand':K=[(.0,hw,hw*.88,-.03 if fem else 0),(.10,hw*.97,hw*.84,-.02 if fem else 0),(.45,.168*W,.140,0),(.80,.166*W,.138,-.006),(.97,(.142 if m else .150)*W,.112,0),(1.10,(.155 if m else .150)*W,.112,0),(1.22,.168*W,.108,-.006),(1.285,.150*W,.090,-.012),(1.33,.090,.070,-.018),(1.36,.060,.060,-.02)]
    else:K=[(.0,.19,.15,-.02),(.70,.185,.150,-.02),(.85,.168*W,.135,-.01),(.97,.146*W,.116,0),(1.10,.156*W,.112,0),(1.22,.168*W,.108,-.006),(1.285,.150*W,.090,-.012),(1.33,.090,.070,-.018),(1.36,.060,.060,-.02)]
    P0=prof(K);P=lambda z:P0(z);TR=lambda V:V                                     # canonical space; placed at the end
    short=kind=='worker';zb=.50 if short else .045
    vee=lambda p,g=0.:np.maximum(np.maximum(np.abs(p[0])-(.004+g+.50*np.maximum(p[2]-1.215,0)),1.210-g-p[2]),-(p[1]+.012))
    b0_=drape(P,r,6,.011 if m else .009,True,zb if pose=='stand' else .72,1.352);slit=lambda p,g,t:np.maximum(np.maximum(np.abs(p[0]+.02)-g*ss(t,0.,p[2])-.002,p[2]-t),-p[1]);body=lambda p:np.maximum(np.maximum(b0_(p),-vee(p)),-slit(p,.15,.46) if big else -9.);smooth=drape(P,r,0,0.,False,.5,1.40)
    V,Q=nets(lambda p:np.maximum(np.maximum(smooth(p)+.012,1.10-p[2]),p[2]-1.335),(-.17,-.13,1.08),(.17,.13,1.36),.009);uv=np.zeros((*Q.shape,2));uv[...]=((cell%4+.985)/4,1-(cell//4+.985)/2);F.add(V,Q,'face',(1,1,1),uv,300,30)
    if pose=='floor':
        ph=r.uniform(0,6,3);q=body;body=lambda p:U(q(p),np.maximum(U(ell(p,(0,.135,.665),(.205,.265,.105)),ell(p,(0,-.10,.660),(.185,.150,.100)),.05)-.006*np.sin(p[0]*36+p[1]*20+ph[0])*np.sin(p[1]*13+ph[1])-.004*np.sin(p[1]*44+ph[2]),.567-p[2]),.075)
    if pose=='bench':
        ph=r.uniform(0,6,3);q=body;body=lambda p:np.minimum(U(q(p),U(rbox(p,(0,.130,.805),(.180,.245,.075),.07),cap(p,(0,.325,.79),(0,.330,.42),.115,.130)-.010*np.sin(np.arctan2(p[0],p[1]-.33)*6+ph[0]+p[2]*5),.07)-.005*np.sin(p[1]*30+p[0]*16+ph[1]),.07),9)
        q2=body;body=lambda p:np.maximum(q2(p),np.maximum(.375-p[2],-9))
    lo=(-.29,-.29,.0) if not big else (-.33,-.33,0);hi=(.29,.29 if pose=='stand' else .50,1.40);V,Q=nets(body,lo,hi,.0095);F.add(V,Q,pat,c,cyl_uv(V,Q),5200,300)
    if fem and pose=='stand':                                                                                                      # red under-robe showing at the hem
        q=drape(P,r,6,.009,False,.030,.16);V,Q=nets((lambda p:q(p)+.013) if not big else (lambda p:np.maximum(drape(P,np.random.default_rng(5),5,.009,False,.035,.56)(p)+.015,-slit(p,.085,.22))),(-.27,-.27,.0),(.27,.27,.19 if not big else .60),.009);F.add(V,Q,'kimA',(.52,.10,.09),cyl_uv(V,Q),900,60)
    if short:
        for s in(-1,1):
            F.code=(0.,2. if s>0 else 4.);fn=lambda p,s=s:U(cap(p,(s*.075,.0,.60),(s*.082,.018,.44),.068,.053),U(cap(p,(s*.082,.018,.44),(s*.083,-.022,.30),.049,.052),cap(p,(s*.083,-.018,.28),(s*.083,-.018,.07),.048,.031),.03),.03);V,Q=nets(fn,(s*.08-.1,-.12,.02),(s*.08+.1,.12,.62),.009);uv=np.zeros((*Q.shape,2));uv[...]=((cell%4+.985)/4,1-(cell//4+.985)/2);F.add(V,Q,'face',(.93,.88,.86),uv,700,60)
    F.code=(0.,0.)
    if kind=='samurai':
        q=drape(prof([(.0,.255,.190,0),(.45,.215,.165,0),(.80,.180,.146,0),(.985,.148,.118,0),(1.1,.148,.118,0)]),r,3,.006,False,.085,1.00,(.985,1.2),14);V,Q=nets(q,(-.32,-.28,.05),(.32,.28,1.03),.0095);F.add(V,Q,'kimB',np.array([(.17,.17,.19),(.22,.19,.14),(.13,.16,.17)][r.integers(3)]),cyl_uv(V,Q),4200,220)
    # obi
    z0,z1=(.955,1.045) if m else (.965,1.180);q=lambda p:np.maximum(np.maximum(drape(P,np.random.default_rng(3),0,.0,False,.5,1.5)(p)-.0165-.0018*np.sin(p[2]*95+2*np.sin(p[0]*11)),z0-p[2]),p[2]-z1);V,Q=nets(q,(-.21,-.18,.92),(.21,.18,1.21),.0085);F.add(V,Q,'kimE' if fem else 'kimA',obi,cyl_uv(V,Q),1500,120)
    if fem and not big:
        q=lambda p:U(rbox(p,(0,-.150,1.085),(.135,.050,.100),.035)-.004*np.sin(p[0]*46+p[2]*18),rbox(p,(0,-.158,.950),(.095,.022,.110),.020),.02);V,Q=nets(q,(-.17,-.23,.80),(.17,-.06,1.22),.0085);F.add(V,Q,'kimE',obi*1.05,np.stack([V[:,0][Q]*3.3,V[:,2][Q]*3.3],2),1100,90);b=B();b.rod((-.137,.10,1.075),(.137,.10,1.075),.006,(.80,.76,.66));F.solid(b.f if 0 else [])
    if m and not haori and kind!='samurai':q=lambda p:rbox(p,(.03,-.137,1.0),(.055,.022,.030),.014);V,Q=nets(q,(-.06,-.18,.95),(.12,-.09,1.05),.008);F.add(V,Q,'kimC',obi,pl_uv(V,Q),260,30)
    # collars: white under-collar, then left over right
    def path(s,k):                                         # nape, side of the neck, then down across the chest
        L=[(0,-.09,1.338+k*.5),(s*.045,-.075,1.340+k*.5),(s*.072,-.030,1.336+k*.5),(s*(.073-k*.6),.02,1.318+k*.3),(s*(.053-k*.8),.07,1.270),(s*(.024-k*.8),.10,1.212),(-s*(.006+k*.8),.12,1.155),(-s*(.032+k*.8),.12,1.10),(-s*(.050+k*.8),.12,1.045),(-s*.058,.12,1.01)];q=np.array(L).T.copy()
        for _ in range(8):
            v=smooth(q);g=np.stack([(smooth([q[a]+(2e-3 if a==b_ else 0) for a in range(3)])-v)/2e-3 for b_ in range(3)]);g[2]*=.2;q=q-g*v/((g*g).sum(0)+1e-3)*.8
        return q.T
    cc=c*.90 if not fem else (.095,.085,.095)
    for s,k,o_,wd,col_,mm in((1,.014,.001,.017,(.84,.82,.76),'kimA'),(-1,.014,.003,.017,(.84,.82,.76),'kimA'),(1,.0,.004,.024,cc,'kimA'),(-1,.0,.0085,.024,cc,'kimA')):
        t_=band(path(s,k),0,wd);q=lambda p:np.maximum(U(np.abs(smooth(p)-o_-.0035)-.0062,t_(p),.0)if 0 else -U(-(np.abs(smooth(p)-o_-.0035)-.0066),-t_(p),.004),(1.168 if fem else 1.03)-p[2]);V,Q=nets(q,(-.13,-.14,1.00),(.13,.17,1.40),.0045);F.add(V,Q,mm,np.array(col_),pl_uv(V,Q),900,70)
    # arms
    sl=[];arms_={}
    for s,nm in((1,arms[0]),(-1,arms[1])):
        e,w=[np.array(v)*(s,1,1)+(0,0,r.uniform(-.008,.008)) for v in ARM[nm]];e=e*(W,1,1);drop=(.46 if kind=='shinzo' else .52 if big else .33) if fem else .245
        if nm=='shoulder':drop*=.7
        def arm(V,s=s,e=e,w=w,on=nm=='down'):                    # upper-arm and forearm weights along the limb
            if not on:return np.zeros((len(V),2),F4)
            h=np.array((s*.118*W,-.012,1.252));t=((V-h)@(e-h))/((e-h)@(e-h));f=(w-e)/np.linalg.norm(w-e);return np.stack([s*(ss(-.05,.45,t)+ss(-.05,.06,(V-e)@f)),np.zeros(len(V))],1).astype(F4)
        F.code=lambda V,s=s,on=nm=='down':np.tile(np.array((2.*s if on else 0.,0.),F4),(len(V),1))
        if haori:arms_[s]=arm
        if haori:hand(F,w-(w-e)/np.linalg.norm(w-e)*.012,(w-e) if nm not in('fold','lap') else (-s*.75,.35,-.3),dict(down=(s,.25,.1),chest=(0,1,.3)).get(nm,(s*.5,.2,1)),s,nm=='pole',cell,.92);sl.append((s,e,w));continue
        F.code=arm
        fn,l_,h_=sleeve(r,(s*.118*W,-.012,1.252),e,w,drop,.050*W if not big else .060);V,Q=nets(fn,l_,h_,.0092);ax=(w-e)/np.linalg.norm(w-e);F.add(V,Q,pat,c,np.stack([(V@ax)[Q]*3.3,(V[:,2]*.6+V[:,1])[Q]*3.3],2),2300,130)
        f=w-e;f/=np.linalg.norm(f);g=nm in('pole','shoulder','umb','carry');up=dict(down=(s,.25,.1),fold=(0,.8,.6),lap=(0,.35,1),chest=(0,1,.3)).get(nm,(s*.5,.2,1));fw=f if nm not in('fold','lap') else np.array((-s*.75,.35,-.30 if nm=='lap' else -.45))
        F.code=lambda V,s=s,on=nm=='down':np.tile(np.array((2.*s if on else 0.,0.),F4),(len(V),1))
        hand(F,w-f*.012,fw,up,s,g,cell,.92 if m else .82)
    F.code=(0.,0.)
    if haori:
        hc=np.array(haori);Ph=prof([(.0,.20,.165,-.012),(.62,.200,.160,-.012),(.97,.182,.150,-.006),(1.10,.180,.142,-.004),(1.22,.184,.136,-.008),(1.285,.168,.120,-.014),(1.33,.116,.094,-.02),(1.37,.09,.08,-.02)]);q=drape(Ph,r,5,.010,False,.66 if m else .06,1.345,(1.0,1.12))
        g=lambda p:np.maximum(q(p),-np.maximum(np.abs(p[0])-(.036+.050*ss(1.15,.7,p[2])+.075*ss(1.13,1.31,p[2])),-p[1]));V,Q=nets(g,(-.30,-.27,.62),(.30,.25,1.40),.0095);F.add(V,Q,'kimA',hc,cyl_uv(V,Q),3000,170)
        for s,e,w in sl:F.code=arms_[s];fn,l_,h_=sleeve(r,(s*.121*W,-.014,1.254),e*(1.03,1,1),w,.29,.058);V,Q=nets(fn,l_,h_,.0095);F.add(V,Q,'kimA',hc,pl_uv(V,Q),1900,110)
        F.code=(0.,0.);b=B();yc=.150;[b.rod(u_,v_,.0038,(.62,.60,.54),n=6) for u_,v_ in(((-.050,yc-.008,1.115),(0,yc+.006,1.085)),((.050,yc-.008,1.115),(0,yc+.006,1.085)),((0,yc+.006,1.085),(-.008,yc+.008,1.02)),((0,yc+.006,1.085),(.010,yc+.008,1.015)))];F.solid(b.f)
    if big:
        Ph=prof([(-.19,.475,.475,-.225),(-.10,.460,.435,-.19),(.02,.430,.385,-.14),(.12,.40,.34,-.11),(.5,.28,.23,-.045),(.97,.215,.170,-.012),(1.10,.205,.150,-.010),(1.20,.200,.130,-.016),(1.27,.180,.110,-.022),(1.32,.13,.09,-.03),(1.36,.10,.08,-.035)]);q=drape(Ph,r,6,.018,False,.0,1.33,(1.0,1.15));g=lambda p:np.maximum(q(p),-np.maximum(np.abs(p[0])-(.075+.13*ss(1.2,.2,p[2])+.10*ss(.35,-.1,p[2])),-p[1]-.0))
        zh=lambda p,i:-.135-.014*i+.17*ss(-.10,.26,p[1])            # the hem trails behind and is lifted in front
        op=lambda p,i:np.maximum(np.abs(p[0])-(.075-.012*i+.13*ss(1.2,.2,p[2])+.10*ss(.35,-.1,p[2])),-p[1])
        V,Q=nets(lambda p:np.maximum(g(p),zh(p,0)-p[2]),(-.53,-.74,-.19),(.53,.32,1.38),.0125);F.add(V,Q,'kimG',(1,1,1),cyl_uv(V,Q,r=.26,s=2.2),6200,340)
        for i,cl in enumerate(((.10,.17,.16),(.62,.50,.28),(.50,.055,.06))):                                 # rolled, padded hems and front edges, one robe under the other
            def lay(p,i=i):
                d=q(p)+.004+.020*i;e=np.maximum(np.abs(d)-.0125,np.minimum(np.abs(op(p,i+.5))-.020,np.abs(p[2]-zh(p,i+1))-.026));e=np.maximum(e,-op(p,i+1.6));return np.maximum(np.maximum(e,zh(p,i+2.4)-p[2]),p[2]-1.16)
            V,Q=nets(lay,(-.53,-.74,-.20),(.53,.32,1.20),.0105);F.add(V,Q,'kimA',cl,pl_uv(V,Q),2200,120)
        q=None
        q=lambda p:np.minimum(U(rbox(p,(0,.200,1.060),(.190-.25*np.abs(p[2]-1.06),.068,.105),.045)-.005*np.sin(p[0]*34+p[2]*20),rbox(p,(0,.232+.05*(.95-p[2]),.700),(.165+.05*(.9-p[2]),.020,.300),.016)-.005*np.sin(p[0]*26+p[2]*5),.03),rbox(p,(.035,.262+.05*(.95-p[2]),.800),(.120,.014,.190),.012)-.003*np.sin(p[0]*33));V,Q=nets(q,(-.24,.10,.36),(.24,.34,1.20),.0095);F.add(V,Q,'kimH',(1,1,1),np.stack([V[:,0][Q]*2.6,V[:,2][Q]*2.6],2),3200,170)
    # feet
    if pose!='floor':
        fz=0 if pose=='stand' else .355;fy=0 if pose=='stand' else .355
        for s in(-1,1):
            F.code=(0.,2. if s>0 else 4.);x=s*.072;a=s*.14;fn=lambda p:D(U(cap(p,(x,fy-.055,fz+.062),(x+a*.10,fy+.100,fz+.046),.034,.026),cap(p,(x,fy-.045,fz+.075),(x,fy-.05,fz+.15),.032,.036),.03),rbox(p,(x-s*.012,fy+.125,fz+.045),(.0025,.03,.04),.002),.004)
            if big:sole=fn;fn=lambda p:U(sole(p),np.minimum.reduce([cap(p,(x+s*(-.022+.0115*i),.088-.006*i,.043),(x+s*(-.025+.0125*i),.122-.0075*i,.040),.0098-.0010*i,.0088-.0009*i) for i in range(5)]),.004)
            V,Q=nets(lambda p:np.maximum(fn(p),fz+.026-p[2]),(x-.07,fy-.13,fz),(x+.07,fy+.17,fz+.17),.007 if not big else .0045)
            if short or big:uv=np.zeros((*Q.shape,2));uv[...]=((cell%4+.985)/4,1-(cell//4+.985)/2);F.add(V,Q,'face',(.90,.85,.82) if short else (.96,.92,.90),uv,420 if short else 1500,40)
            else:F.add(V,Q,'kimA',(.93,.91,.86) if fem or kind=='samurai' else (.16,.18,.24),pl_uv(V,Q),420,40)
            b=B();wc=(.44,.31,.20);th=[(x+(.047+.004*math.sin(t))*math.cos(t)*(1.12 if tall else 1),fy+.020+.130*math.sin(t),fz+.018) for t in np.linspace(0,2*math.pi,15)[:-1]];b.slab(th,.020 if not tall else .03,wc if not tall else (.03,.025,.025));b.rod((x,fy+.095,fz+.03),(x-.034,fy+.02,fz+.055),.006,(.30,.06,.05) if fem else (.08,.07,.07));b.rod((x,fy+.095,fz+.03),(x+.034,fy+.02,fz+.055),.006,(.30,.06,.05) if fem else (.08,.07,.07))
            if tall:[b.slab([(x-.045,fy+y,-tall),(x+.045,fy+y,-tall),(x+.040,fy+y,.012),(x-.040,fy+y,.012)],.022,(.03,.025,.025)) for y in((-.070,.022,.110) if tall>.05 else (-.05,.075))]
            F.solid(b.f)
    F.code=(0.,0.)
    # head: slight turn and tilt
    yw,pt,rl=r.uniform(-.28,.28),r.uniform(-.10,.02)-(.05 if pose!='stand' else 0),r.uniform(-.06,.06)
    if prop in('yoke','umbrella'):yw*=.4
    if big:yw*=.25;rl*=.3
    if fem:pt=min(pt,-.015)*.6
    cy,sy,cp,sp,cr,sr=math.cos(yw),math.sin(yw),math.cos(pt),math.sin(pt),math.cos(rl),math.sin(rl);A=np.array([[cy,-sy,0],[sy,cy,0],[0,0,1]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cr,0,sr],[0,1,0],[-sr,0,cr]]);T=np.eye(4);T[:3,:3]=A;T[:3,3]=np.array((0,-.030,1.345))+A@np.array((0,.034,.125))
    neck=lambda V:np.stack([np.zeros(len(V)),ss(1.335,1.385,V[:,2])],1).astype(F4)
    F.code=neck;n0=len(F.raw);head(F,T,dict(man=m,jaw=r.uniform(.94,1.14) if m else r.uniform(.84,.94),wide=r.uniform(.96,1.04)*(1 if m else .96),nose=r.uniform(-.003,.004) if m else r.uniform(-.005,-.001),cell=cell,hair='man' if m else 'oiran' if big else 'woman',scarf=prop=='scarf',hc=(1,1,1) if cell!=1 else (3.2,3.2,3.2)))
    F.raw[n0:]=[(*q[:3],(0.,1.)) for q in F.raw[n0:]];F.code=(0.,0.)
    # props, in canonical space
    b=B()
    if kind=='samurai':
        for a,l in((0,.86),(.05,.50)):b.rod((-.135,.13-l*.16,1.03+a),(-.215,.10-l*.90,.86+a),.0135,(.045,.035,.04),n=9);b.rod((-.135,.13-l*.16,1.03+a),(-.105,.195,1.115+a),.0125,(.16,.14,.12),n=9);b.rod((-.137,.128-l*.16,1.027+a),(-.135,.134-l*.16,1.034+a),.034,(.10,.09,.08),n=10)
    if prop=='hat':b2=B();pp.hat(b2,0,.27,.17,(.52,.41,.24));F.solid([(m_,[(x,y-.005,z+1.535) for x,y,z in p_],c_) for m_,p_,c_ in b2.f],(0.,1.))
    if prop=='bundle':q=lambda p:U(ell(p,(0,-.225,1.17),(.185,.120,.165))-.006*np.sin(p[0]*30+p[2]*26)*np.sin(p[2]*17),cap(p,(-.05,-.17,1.33),(.05,-.17,1.33),.022),.05);V,Q=nets(q,(-.24,-.38,.96),(.24,-.07,1.40),.010);F.add(V,Q,'kimF',np.array([(.12,.24,.17),(.22,.13,.28),(.34,.10,.09)][r.integers(3)]),pl_uv(V,Q),1500,120);b.rod((.085,.045,1.30),(.03,-.13,1.345),.017,(.16,.22,.18),n=8);b.rod((-.085,.045,1.30),(-.03,-.13,1.345),.017,(.16,.22,.18),n=8)
    F.solid(b.f);b=B();F.code=(0.,6.)
    if prop=='tray':
        b.slab([(-.20,.30,1.02),(.20,.30,1.02),(.20,.56,1.02),(-.20,.56,1.02)],.022,(.30,.045,.03))
        for x,y in((-.10,.42),(.10,.46),(.0,.37)):b.loft([(1.032,.026,.026,x,y,(.80,.78,.72)),(1.075,.036,.036,x,y,(.86,.84,.78))],n=14)
    if prop=='lantern':b.rod((.152,.285,1.055),(.175,.66,1.20),.009,(.10,.07,.05),n=8);pp.lamp(b,.175,.66,.985,.105,.165)
    if prop=='pole':b.rod((.150,.290,.72),(.150,.325,2.20),.012,(.10,.07,.05),n=8);pp.lamp(b,.150,.325,2.0,.165,.26)
    def crest(C,u_,v_,r_,col):                              # an invented house's crest: three discs in a ring
        C,u_,v_=map(lambda q:np.array(q,float),(C,u_,v_));P=lambda a,l,c=(0,0):tuple(C+u_*(c[0]+math.cos(a)*l)*r_+v_*(c[1]+math.sin(a)*l)*r_)
        for i in range(16):a0,a1=i*math.pi/8,(i+1)*math.pi/8;b.add('folk',[P(a0,1),P(a1,1),P(a1,.84),P(a0,.84)],col)
        for c in((0,.36),(-.34,-.22),(.34,-.22)):b.add('folk',[P(i*math.pi/5,.28,c) for i in range(10)],col)
    if prop=='box':                                         # large box lantern with the crest, carried low in front
        x0,y0,R0=.150,.500,.150;INK=(.035,.030,.032);b.rod((.150,.225,1.075),(.150,.520,1.085),.012,INK,n=8);[b.rod((x0+a,y0,.935),(x0,y0,1.083),.005,INK) for a in(-.10,.10)]
        b.loft([(z_,R0,R0,x0,y0,(1,.95,.88)) for z_ in(.415,.53,.65,.77,.885)],'lantern',28)
        for z_,h_ in((.380,.045),(.880,.055)):b.loft([(z_,R0*1.05,R0*1.05,x0,y0,INK),(z_+h_,R0*1.05,R0*1.05,x0,y0,INK)],n=28)
        for k_ in range(4):
            t=k_*math.pi/2+math.pi/2;c_,s_=math.cos(t),math.sin(t)
            def W_(a,z_):return (x0+R0*1.045*math.cos(t+a/R0),y0+R0*1.045*math.sin(t+a/R0),z_)
            for i in range(20):a0,a1=i*math.pi/10,(i+1)*math.pi/10;b.add('folk',[W_(math.cos(a)*l*.105,.65+math.sin(a)*l*.105) for a,l in((a0,1),(a1,1),(a1,.85),(a0,.85))],INK)
            for cx_,cz_ in((0,.36),(-.34,-.22),(.34,-.22)):b.add('folk',[W_((cx_+math.cos(i*math.pi/6)*.28)*.105,.65+(cz_+math.sin(i*math.pi/6)*.28)*.105) for i in range(12)],INK)
    if prop=='umbrella':                                    # shaft of nine shaku, black lacquer bound with rattan; held so that its canopy is over the one in front
        e_=np.array((.13,.185,.60));o_=np.array((.0,.325,1.16));A_,Z_=o_-e_*1.0,o_+e_*3.28;b.rod(A_,Z_,.0145,(.035,.028,.028),n=9)
        for k_ in np.arange(1.35,2.9,.16):b.rod(o_+e_*(k_-1),o_+e_*(k_-.94),.0165,(.52,.36,.16),n=9)
        cx_,cy_,cz,n=float(Z_[0])-.01,float(Z_[1])-.02,2.98,36;R1=lambda a,h:[(cx_+a*math.cos(i*2*math.pi/n),cy_+a*math.sin(i*2*math.pi/n),h) for i in range(n)];rr=[(.98,cz-.15),(.74,cz-.02),(.42,cz+.10),(.06,cz+.19)];cc=[(.36,.05,.045),(.60,.55,.45),(.36,.05,.045)]
        for j in range(3):
            q,q2=R1(*rr[j]),R1(*rr[j+1])
            for i in range(n):k=(i+1)%n;z=1 if i%2 else .90;b.add('folk',[q[i],q[k],q2[k],q2[i]],tuple(v*z for v in cc[j]))
        for i in range(8):
            t=(i+.5)*math.pi/4;ra=np.array((math.cos(t),math.sin(t),0));v_=np.array((-ra[0]*.24,-ra[1]*.24,.13));v_/=np.linalg.norm(v_);u_=np.array((-ra[1],ra[0],0));nn=np.array((ra[0]*.13,ra[1]*.13,.24));nn/=np.linalg.norm(nn);c_=np.array((cx_,cy_,0))+ra*.853+np.array((0,0,cz-.083));[crest(c_+nn*g_,u_,v_,.092,(.88,.82,.70)) for g_ in(.012,-.012)]
    if prop=='yoke':
        b.rod((.128,-.88,1.375),(.128,.0,1.352),.017,(.50,.38,.22),n=9);b.rod((.128,.0,1.352),(.128,.88,1.375),.017,(.50,.38,.22),n=9)
        for y in(-.80,.80):
            for a in(-.12,.12):b.rod((.128+a,y,.70),(.128,y,1.37),.005,(.42,.35,.23),n=5)
            b.loft([(.36,.155,.155,.128,y,(.52,.40,.26)),(.38,.165,.165,.128,y,(.55,.42,.27)),(.70,.195,.195,.128,y,(.60,.47,.30))],n=20)
            for h in(.44,.62):b.loft([(h,.178+(h-.44)*.08,.178+(h-.44)*.08,.128,y,(.36,.27,.15)),(h+.02,.181+(h-.44)*.08,.181+(h-.44)*.08,.128,y,(.36,.27,.15))],n=20)
            for _ in range(7):b.ball(.128+r.uniform(-.1,.1),y+r.uniform(-.1,.1),.715,.055,.055,.045,np.array(goods or (.20,.31,.13))*r.uniform(.8,1.15),n=9,k=6)
    F.solid(b.f)
    # stance: lean, then size and lowering
    def place(V):V=np.array(V,float);V=V.copy();V[...,0]+=sway*np.clip(V[...,2]/1.0,0,1.6)**1.5;V[...,2]+=dz;V*=S;V[...,2]+=tall;return V
    F.meta=[S,dz*S+tall,float(arms[0]=='down' and pose=='stand'),float(arms[1]=='down' and pose=='stand'),float(fem)];return F,place
def simplify(V,Q,uv,n,rig):
    T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);uvt=np.concatenate([uv[:,[0,1,2]],uv[:,[0,2,3]]]);me=bpy.data.meshes.new('t');me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype(F4).ravel());me.loops.add(len(T)*3);me.loops.foreach_set('vertex_index',T.astype(np.int32).ravel());me.polygons.add(len(T));me.polygons.foreach_set('loop_start',np.arange(0,len(T)*3,3,dtype=np.int32));l=me.uv_layers.new(name='UVMap');l.uv.foreach_set('vector',uvt.astype(F4).ravel());me.uv_layers.new(name='rig').uv.foreach_set('vector',rig[T].astype(F4).ravel());me.update(calc_edges=True);me.validate()
    ob=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(ob);md=ob.modifiers.new('d','DECIMATE');md.ratio=min(1,n/max(len(T),1));md.use_collapse_triangulate=True;e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());m2=e.to_mesh();m2.calc_loop_triangles();nv=len(m2.vertices);v=np.empty(nv*3,F4);m2.vertices.foreach_get('co',v);nt=len(m2.loop_triangles);t=np.empty(nt*3,np.int32);m2.loop_triangles.foreach_get('vertices',t);lo=np.empty(nt*3,np.int32);m2.loop_triangles.foreach_get('loops',lo);u=np.empty(len(m2.loops)*2,F4);m2.uv_layers[0].uv.foreach_get('vector',u);g=np.empty(len(m2.loops)*2,F4);m2.uv_layers[1].uv.foreach_get('vector',g);rv=np.zeros((nv,2),F4);rv[t]=g.reshape(-1,2)[lo];e.to_mesh_clear();bpy.data.objects.remove(ob);bpy.data.meshes.remove(me);return v.reshape(-1,3),t.reshape(-1,3),u.reshape(-1,2)[lo].reshape(-1,3,2),rv
def bake(F,place,path):
    o={};k=0
    for lod in(0,1):
        G={}
        for V,Q,m,col,uv,hi,lo,rg in F.parts:v,t,u,g=simplify(place(V),Q,uv,hi*.68 if not lod else max(lo*.52,16),rg);G.setdefault(m,[]).append((v,t,u,np.tile(np.clip(np.array(col,F4),0,4),(len(v),1)),g))
        for m,P,c,k_ in F.raw:
            v=place(np.array(P,float));t=np.array([(0,i,i+1) for i in range(1,len(P)-1)]);G.setdefault(m,[]).append((v,t,np.zeros((len(t),3,2)),np.tile(np.array(c,F4),(len(v),1)),np.tile(np.array(k_,F4),(len(v),1))))
        for m,L in G.items():
            n=0;T=[]
            for v,t,u,c,g in L:T.append(t+n);n+=len(v)
            for a,b in(('v',np.concatenate([x[0] for x in L])),('t',np.concatenate(T)),('u',np.concatenate([x[2] for x in L])),('c',np.concatenate([x[3] for x in L])),('r',np.concatenate([x[4] for x in L]))):o[f'{lod}@{m}@{a}']=b.astype(np.int32 if a=='t' else F4)
    o['meta']=np.array(F.meta,F4);np.savez(path,**o);return [sum(len(o[k]) for k in o if k.startswith(f'{l}@') and k.endswith('@t')) for l in(0,1)]
D_,FO=('down','down'),('fold','fold');H1,H2,H3=(.13,.135,.15),(.20,.17,.13),(.15,.18,.14)
CAST=[('m','man',dict(haori=H1,arms=D_)),('m','man',dict(prop='scarf',arms=('chest','down'))),('m','samurai',dict(arms=D_)),('m','samurai',dict(prop='hat',haori=(.12,.12,.13),arms=D_)),('m','man',dict(prop='hat',arms=('down','chest'))),('m','man',dict(prop='bundle',arms=('chest','chest'))),
 ('yoke','worker',dict(prop='yoke',arms=('shoulder','down'))),('yoke','worker',dict(prop='yoke',goods=(.62,.64,.66),arms=('shoulder','down'))),('w','woman',dict(arms=FO)),('maid','woman',dict(prop='tray',arms=('carry','carry'))),('lamp','man',dict(prop='lantern',arms=('pole','down'))),('m','man',dict(arms=('down','chest'))),('w','woman',dict(prop='bundle',arms=('chest','chest'))),('m','worker',dict(arms=D_)),
 ('m','man',dict(haori=H2,arms=('chest','down'))),('m','man',dict(haori=H3,arms=D_)),('m','man',dict(arms=D_)),('w','woman',dict(arms=('down','fold'))),('w','woman',dict(arms=FO)),('m','man',dict(haori=(.24,.23,.21),arms=D_)),
 ('pro','man',dict(prop='box',arms=('pole','down'),col=(.12,.125,.14))),('pro','shinzo',dict(col=(.44,.10,.13),arms=FO,pat='kimF',tall=.09,cell=6)),('pro','oiran',dict(tall=.17,arms=('fold','fold'),col=(.74,.70,.62),pat='kimE',cell=7)),('pro','man',dict(prop='umbrella',arms=('umb','umb'),col=(.12,.125,.14))),('pro','shinzo',dict(col=(.44,.10,.13),arms=FO,pat='kimF',tall=.09,cell=6)),('pro','woman',dict(col=(.20,.15,.24),arms=FO,pat='kimD')),
 *[('sit','shinzo',dict(pose='floor',arms=('lap','lap'),col=c_)) for c_ in(KW[0],KW[1],KW[2],KW[4],KW[7])],('bench','man',dict(pose='bench',arms=('lap','lap'))),('bench','man',dict(pose='bench',arms=('lap','chest'),haori=None)),('benchw','woman',dict(pose='bench',arms=('lap','lap'))),('keep','man',dict(pose='floor',arms=('lap','lap'))),('keep','man',dict(pose='floor',arms=('lap','chest'))),('pro','woman',dict(col=(.13,.12,.115),arms=FO,pat='kimB'))]
if __name__=='__main__':
    i,n=map(int,sys.argv[sys.argv.index('--')+1].split('/'));only=sys.argv[sys.argv.index('--')+2:]
    for j,(t,k,o) in enumerate(CAST):
        if (str(j) in only) if only else j%n==i:F,pl=person(1000+j*7,k,**o);print('fig',j,k,bake(F,pl,f'{OUT}/{j:02d}.npz'),round(time.time()-t0,1),flush=True)
