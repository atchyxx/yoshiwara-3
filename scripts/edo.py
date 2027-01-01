"""Late-Edo Shin-Yoshiwara. Street grid from the old plan (plan.py); every building is a reconstruction, no real house is copied."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from geo import *
from out import export
import plan
from plan import KEN,U,V,W,L
import town,people
r2=np.random.default_rng(1868)            # everything added on top of the first layout draws from its own stream
rng=np.random.default_rng(1657);k=KEN
PL=2.7;FL=1.55;WL=.75;DT=5.0                              # heights: quarter, paddies, moat water, embankment crest
A0,A1,B0,B1=-23.3*k,116.5*k,-84*k,95*k;MO=2.5*k           # quarter platform and moat width (plan: 1 jo 5 shaku)
fronts=[];lamps=[];foot=[];labels=[]
DK=(.36,.30,.27);MD=(.60,.51,.44);RED=(1.0,.40,.27);TC=(.37,.35,.335);PW=(1.18,1.13,1.02)
# ---------- 50-ken road (S curve) and heights
RP=np.array([(-46,0),(-56,-5.5),(-69,-16),(-86,-29),(-98,-37.5),(-113,-41),(-129,-39),(-143,-35.5),(-153,-34)],float)
def spl(C,n=8):
    Q=[]
    for i in range(len(C)-1):
        a,b,c,d=C[max(i-1,0)],C[i],C[i+1],C[min(i+2,len(C)-1)]
        for t in np.arange(n)/n:Q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(Q+[C[-1]])
RD=spl(RP);RS=np.r_[0,np.cumsum(np.hypot(*np.diff(RD,axis=0).T))]
sst=lambda x:x*x*(3-2*x)
def roadz(s):return PL+(DT-PL)*sst(np.clip((s-62)/(RS[-1]-68),0,1))
def height(a,b):
    a=np.asarray(a,float);b=np.asarray(b,float);z=FL+.25*np.sin(a/61+b/83)+.18*np.sin(a/29-b/47)
    d2=np.full(a.shape,1e9);s=np.zeros(a.shape)
    for p,ss in zip(RD,RS):d=(a-p[0])**2+(b-p[1])**2;m=d<d2;d2=np.where(m,d,d2);s=np.where(m,ss,s)
    d=np.sqrt(d2);f=sst(np.clip((19-d)/6,0,1));z=z*(1-f)+roadz(s)*f
    dd=np.abs(a+158);z=np.maximum(z,np.minimum(DT,DT-(dd-5.2)*.62))       # Nihon-zutsumi
    c=np.abs(a+178);z=np.where(c<4.2,.2,z)                               # San'ya canal
    q=(a>=A0)&(a<=A1)&(b>=B0)&(b<=B1);o=(a>=A0-MO)&(a<=A1+MO)&(b>=B0-MO)&(b<=B1+MO)
    br=(np.abs(b)<4.6)&(a<A0+1)
    return np.where(q|(o&br),PL,np.where(o,-.2,z))
hz=lambda a,b:float(height(a,b))
# ---------- primitives
def beam(m,a,b,w,h,col,up=(0,0,1),caps=False):
    a,b=np.array(a,float),np.array(b,float);t=b-a;l=np.linalg.norm(t)
    if l<1e-4:return
    t/=l;s=np.cross(t,up);n=np.linalg.norm(s);s=s/n if n>1e-5 else np.array([1.,0,0]);v=np.cross(s,t);s=s*w/2;v=v*h/2;o=float(rng.random());u=l/1.6
    A=[a-s-v,a+s-v,a+s+v,a-s+v];B=[p+(b-a) for p in A]
    for i in range(4):
        j=(i+1)%4;q=o+i*.17;tk=(w if i%2==0 else h)/.55;face(m,[tuple(A[i]),tuple(B[i]),tuple(B[j]),tuple(A[j])],[(o,q),(o+u,q),(o+u,q+tk),(o,q+tk)],col)
    if caps:
        for q in(A[::-1],B):face(m,[tuple(p) for p in q],[(o,o),(o+.05,o),(o+.05,o+.05),(o,o+.05)],col)
def lantern(x,y,z,R=.15,H=.21,col=(1,.93,.86)):
    pr=[(R*.55,-H),(R*.92,-H*.6),(R,0),(R*.92,H*.6),(R*.55,H)];n=8;an=[i*2*math.pi/n for i in range(n+1)]
    for (r0,h0),(r1,h1) in zip(pr,pr[1:]):
        for i in range(n):face('lantern',[(x+r*math.cos(t),y+r*math.sin(t),z+h) for r,t,h in((r0,an[i],h0),(r0,an[i+1],h0),(r1,an[i+1],h1),(r1,an[i],h1))],[(i/3,h0*2),(i/3+.3,h0*2),(i/3+.3,h1*2),(i/3,h1*2)],col)
    for h in(-H,H):beam('timber',(x,y,z+h-.02),(x,y,z+h+.02),R*1.15,R*1.15,DK,up=(1,0,0),caps=True)
class Fr:
    """frame on a frontage: s along it, o out towards the street, z up"""
    def __init__(s,p,q,n):
        p,q,n=map(lambda v:np.array(v,float),(p,q,n));d=(q-p)/np.hypot(*(q-p))
        if d[1]*n[0]-d[0]*n[1]<0:p,q=q,p;d=-d
        s.p,s.d,s.n,s.l=p,d,n/np.hypot(*n),float(np.hypot(*(q-p)));s.up=(s.n[0],s.n[1],0)
    def P(s,a,o,z):return(float(s.p[0]+s.d[0]*a+s.n[0]*o),float(s.p[1]+s.d[1]*a+s.n[1]*o),float(z))
    def rect(s,m,a0,a1,o,z0,z1,col,su=.62,uv=None):face(m,[s.P(a0,o,z0),s.P(a1,o,z0),s.P(a1,o,z1),s.P(a0,o,z1)],uv or [(a0*su,z0*su),(a1*su,z0*su),(a1*su,z1*su),(a0*su,z1*su)],col)
    def flat(s,m,a0,a1,o0,o1,z,col,su=.62):face(m,[s.P(a0,o1,z),s.P(a1,o1,z),s.P(a1,o0,z),s.P(a0,o0,z)],[(a0*su,o1*su),(a1*su,o1*su),(a1*su,o0*su),(a0*su,o0*su)],col)
    def side(s,m,a,o0,o1,z0,z1,col,su=.62):face(m,[s.P(a,o0,z0),s.P(a,o1,z0),s.P(a,o1,z1),s.P(a,o0,z1)],[(o0*su,z0*su),(o1*su,z0*su),(o1*su,z1*su),(o0*su,z1*su)],col)
    def h(s,m,a0,a1,o,z,w,h,col):beam(m,s.P(a0,o,z),s.P(a1,o,z),w,h,col)
    def v(s,m,a,o,z0,z1,w,h,col):beam(m,s.P(a,o,z0),s.P(a,o,z1),w,h,col,up=s.up)
RUV={'kawara':(3.2,2.6),'itabuki':(5,5),'thatch':(3,3)}
def slope(F,mt,a0,a1,o0,z0,o1,z1,col,th=.10):          # roof plane from the eave (o0,z0) to the ridge (o1,z1)
    ru,rv=RUV[mt];L_=math.hypot(o1-o0,z1-z0)/rv;face(mt,[F.P(a0,o0,z0),F.P(a1,o0,z0),F.P(a1,o1,z1),F.P(a0,o1,z1)],[(a0/ru,0),(a1/ru,0),(a1/ru,L_),(a0/ru,L_)],col)
    face('timber',[F.P(a0,o0,z0-th),F.P(a1,o0,z0-th),F.P(a1,o1,z1-th),F.P(a0,o1,z1-th)],[(0,0),(1,0),(1,1),(0,1)],MD);F.rect('timber',a0,a1,o0,z0-th,z0,DK)
    for a in(a0,a1):face('timber',[F.P(a,o0,z0-th),F.P(a,o0,z0),F.P(a,o1,z1),F.P(a,o1,z1-th)],[(0,0),(0,.1),(1,.1),(1,0)],MD)
def gable(F,mt,a0,a1,oF,oB,ze,sl,col,ev=.75,side=.32,wall='shitami',wc=(.85,.8,.76),tiles=True):   # ridge parallel to the street
    om=(oF+oB)/2;zr=ze+sl*abs(oF-oB)/2;x0,x1=a0-side,a1+side;slope(F,mt,x0,x1,oF+ev,ze-sl*ev,om,zr,col);slope(F,mt,x0,x1,oB-ev,ze-sl*ev,om,zr,col)
    for a in(a0,a1):face(wall,[F.P(a,oF,ze-.02),F.P(a,om,zr-.1),F.P(a,oB,ze-.02)],[(0,0),(1.4,.9),(2.8,0)],wc)
    if mt=='kawara':
        F.h('conc',x0,x1,om,zr+.12,.26,.30,np.array(col)*1.15)
        for a in(x0+.05,x1-.05):beam('conc',F.P(a,om+.14,zr+.2),F.P(a,om-.14,zr+.2),.12,.46,np.array(col)*1.1,caps=True)
        if tiles:
            z_=ze-sl*ev
            for i in range(int((x1-x0)/.27)):
                a=x0+.1+i*.27;beam('kawara',F.P(a,oF+ev+.02,z_+.015),F.P(a,om,zr+.015),.085,.075,np.array(col)*1.05)
    elif mt=='itabuki':
        F.h('timber',x0,x1,om,zr+.05,.30,.08,MD)
        for i in range(1,5):
            for sg,oe in((1,oF),(-1,oB)):f=i/5;F.h('bamboo',x0,x1,om+(oe+sg*ev-om)*f,zr-(zr-ze+sl*ev)*f+.05,.05,.05,(.62,.55,.38))
    return om,zr
def tub(F,a,o,z):              # fire-water tub and brooms on the ridge
    x,y,_=F.P(a,o,0);beam('timber',F.P(a-.8,o,z+.28),F.P(a+.8,o,z+.28),.75,.07,MD,caps=True)
    for i in(-.6,.6):F.v('timber',a+i,o,z,z+.28,.10,.10,DK)
    plan.tube(face,'timber',[(x,y,z+.3),(x,y,z+.95)],[.36,.40],(.72,.60,.46),12);face('water',[(x+.36*math.cos(i*math.pi/6),y+.36*math.sin(i*math.pi/6),z+.90) for i in range(12)],[(0,0)]*12,W3)
def barrels(F,a,o,z):          # stacked buckets by the street
    for i,(da,zz) in enumerate(((-.3,0),(0,0),(.3,0),(-.15,.33),(.15,.33),(0,.66))):x,y,_=F.P(a+da,o,0);plan.tube(face,'timber',[(x,y,z+zz),(x,y,z+zz+.30)],[.13,.15],(.80,.66,.48),8)
def noren(F,a0,a1,o,z,h,col,n=4):
    w=(a1-a0)/n;F.h('bamboo',a0-.1,a1+.1,o,z+.02,.035,.035,(.8,.68,.42))
    for i in range(n):
        ph=rng.uniform(0,6);x0=a0+w*i+.012;ww=w-.024
        for j in range(3):
            f=lambda t:.02+.03*math.sin(ph+t*6);t0,t1=j/3,(j+1)/3;face('cloth',[F.P(x0+ww*t0,o+f(t0)*1.6,z-h),F.P(x0+ww*t1,o+f(t1)*1.6,z-h),F.P(x0+ww*t1,o,z),F.P(x0+ww*t0,o,z)],[(0,0),(1,0),(1,1),(0,1)],tuple(np.array(col)*(1+.25*math.sin(ph+t0*7))))
def andon(F,a,o,z,h=.62,w=.13):
    for (x0,y0),(x1,y1) in(((-w,w),(w,w)),((w,w),(w,-w)),((w,-w),(-w,-w)),((-w,-w),(-w,w))):
        face('shoji',[F.P(a+x0,o+y0,z+.08),F.P(a+x1,o+y1,z+.08),F.P(a+x1,o+y1,z+h),F.P(a+x0,o+y0,z+h)],[(0,0),(.3,0),(.3,.5),(0,.5)],(1.15,.98,.70));F.v('timber',a+x0,o+y0,z,z+h+.05,.022,.022,DK)
def upper(F,a0,a1,z0,z1,wd,dk,rail=True,lat=True):      # upper storey front: posts, shoji, rail
    l=a1-a0;m=max(1,round(l/1.94));w=l/m;zs,zh=z0+.42,z1-.55
    F.rect('shikkui',a0,a1,0,zh,z1,PW,.4);F.rect('timber',a0,a1,.01,z0,zs,wd)
    for i in range(m+1):F.v('timber',min(max(a0+i*w,a0+.06),a1-.06),.04,z0,z1,.12,.12,dk)
    for z,h in((zs,.10),(zh,.10),(z1-.08,.14)):F.h('timber',a0,a1,.05,z,.10,h,dk)
    for i in range(m):
        a,b=a0+i*w+.08,a0+(i+1)*w-.08;on=rng.random()<.72;q=rng.uniform(.5,.95);F.rect('shoji' if on else 'paper',a,b,.0,zs,zh,(q,q*.84,q*.60) if on else (.85,.82,.74),.8)
        F.v('timber',(a+b)/2,.03,zs,zh,.05,.05,wd)
        for j in range(1,8):
            if j!=4:F.v('timber',a+(b-a)*j/8,.012,zs,zh,.014,.02,wd)
        for t in(.25,.5,.75):F.h('timber',a,b,.012,zs+(zh-zs)*t,.02,.014,wd)
    if rail:
        R0=.62;F.flat('timber',a0,a1,0,R0+.06,z0+.10,MD)
        for z,h in((z0+.86,.07),(z0+.60,.04),(z0+.14,.09)):F.h('timber',a0,a1,R0,z,.06,h,wd)
        n=max(2,int(l/.26))
        for i in range(n+1):big=i%4==0;F.v('timber',a0+.03+(l-.06)*i/n,R0,z0+.10,z0+(.94 if big else .84),.055 if big else .022,.055 if big else .022,wd)
def pent(F,a0,a1,z,D=1.05,mt='kawara',col=TC):          # small roof over the ground floor
    hi,lo=z+.20,z-.22;slope(F,mt,a0-.05,a1+.05,D,lo,0,hi,col,.06)
    for i in range(int((a1-a0)/.45)+1):F_=min(a0+.05+i*.45,a1);beam('timber',F.P(F_,0,hi-.12),F.P(F_,D-.04,lo-.10),.05,.06,MD)
    if mt=='kawara':
        for i in range(int((a1-a0)/.27)):a=a0+.1+i*.27;beam('kawara',F.P(a,D+.02,lo+.015),F.P(a,0,hi+.015),.085,.075,np.array(col)*1.08)
def lattice(F,a0,a1,z0,z1,o,col,step=.135,w=.05,rails=3):
    n=max(2,round((a1-a0)/step))
    for i in range(n+1):F.v('timber',a0+(a1-a0)*i/n,o,z0,z1,w,w*1.2,col)
    for i in range(rails):F.h('timber',a0,a1,o-.03,z0+(z1-z0)*(i+1)/(rails+1),.03,.05,col)
CL=[(.05,.08,.17),(.34,.10,.05),(.10,.13,.10),(.42,.23,.10),(.06,.07,.10)]
def shell(F,D,z,h1,h2,dk,wc,mt,rc,sl,two=True,back=None):  # side/back walls, roof, footprint
    top=z+h1+(h2 if two else 0);l=F.l;D_=back or D;white=two and rng.random()<.6;PL_=(1,.98,.95) if rng.random()<.7 else (.86,.76,.62);wc_=np.array((1.,.95,.9))*rng.uniform(.6,1.0)
    for a in(.0,l):
        F.side('shitami',a,-D_,0,z-1.2,z+h1 if white else top,wc_,.5)
        if white:F.side('shikkui',a,-D_,0,z+h1,top,PL_,.4)
    F.rect('shitami',0,l,-D_,z-1.2,top,wc_,.5);foot.append([F.P(0,.05,0)[:2],F.P(l,.05,0)[:2],F.P(l,-D,0)[:2],F.P(0,-D,0)[:2]])
    return top
def mark(F,a,o,z):x,y,_=F.P(a,o,0);fronts.append([x,y,z,float(F.n[0]),float(F.n[1])])
def lamp(x,y,z):lamps.append([x,y,z,0,0])
def girou(p,q,n,D,z,kind):
    """brothel: hall with noren, harimise room behind its lattice, wing and rear block round a small court"""
    F=Fr(p,q,n);l=F.l;h1,h2=(3.35,3.1) if kind=='oo' else (3.05,2.8) if kind=='naka' else (2.8,2.55);wd=tuple(np.array(MD)*rng.uniform(.6,1.0));dk=tuple(np.array(DK)*rng.uniform(.75,1.1));rc=hue(np.array(TC)*rng.uniform(.8,1.2));h2+=r2.uniform(-.12,.32);lc=RED if kind=='oo' else wd
    D1=min(D,{'oo':15.5,'naka':12.5,'ko':9.5}[kind]);top=shell(F,D,z,h1,h2,dk,wd,'kawara',rc,.46,back=D1);zt=z+h1-.55;fz=z+.48
    we={'oo':3.6,'naka':2.8,'ko':2.0}[kind];hw=min(l*.58,{'oo':10.5,'naka':7.2,'ko':3.6}[kind]);flip=rng.random()<.5
    ex=(l-we-.5) if flip else .5;e0,e1=ex,ex+we;a0,a1=(e0-hw,e0) if flip else (e1,e1+hw);a0=max(a0,.1);a1=min(a1,l-.1)
    F.flat('stone',0,l,0,.95,z+.06,(.80,.68,.55),.5);F.rect('stone',0,l,.95,z-.1,z+.06,(.55,.53,.50),.5)
    F.rect('timber',0,l,0,zt,z+h1,dk);F.h('timber',0,l,.06,zt+.05,.14,.20,dk)
    # hall
    warm=(1.12,.98,.78);dp=3.2;F.flat('soil',e0,e1,-1.4,.05,z+.07,(.7,.7,.7));F.rect('timber',e0,e1,-1.4,z+.05,fz,wd);F.flat('timber',e0,e1,-dp,-1.4,fz,(1,.9,.78));F.flat('timber',e0,e1,-dp,0,zt,MD)
    for a in(e0,e1):F.side('hall',a,-dp,0,z+.05,zt,warm,.5);F.v('timber',a,.05,z,zt+.05,.17,.17,dk)
    F.rect('shoji',e0,e1,-dp,fz,zt,(1.0,.84,.60),.8)
    for i in range(7):F.v('timber',e0+we*i/6,-dp+.04,fz,zt,.05 if i%2==0 else .02,.03,wd)
    for t in(.02,.3,.62,.97):F.h('timber',e0,e1,-dp+.04,fz+(zt-fz)*t,.03,.035,wd)
    andon(F,e0+.5,-2.1,fz);noren(F,e0+.1,e1-.1,.05,zt-.02,1.0 if kind!='ko' else .75,CL[rng.integers(5)],5 if kind=='oo' else 4)
    # harimise
    rd=3.4;F.flat('cloth',a0,a1,-rd,0,fz,(.60,.56,.36));F.flat('timber',a0,a1,-rd,0,zt,MD);gold=(1.35,.98,.42) if kind!='ko' else (1.05,.93,.74)
    F.rect('hall',a0,a1,-rd,fz,zt,gold,.4)
    for a in(a0,a1):F.side('hall',a,-rd,0,fz,zt,warm,.5)
    nb=max(2,round((a1-a0)/1.9))
    for i in range(nb+1):F.v('timber',a0+(a1-a0)*i/nb,-rd+.04,fz,zt,.06,.05,dk)
    for i in range(nb):                                     # a plain painted band of pine-green and cloud on each sliding door
        c=a0+(a1-a0)*(i+.5)/nb
        for j in range(4):
            y=fz+.35+.28*j+rng.uniform(-.05,.05);x=c+rng.uniform(-.45,.45);w=rng.uniform(.25,.5);w=min(w,x-a0-.05,a1-.05-x)
            if w>.1:face('cloth',[F.P(x+w*math.cos(t)*(1+.12*math.sin(3*t+j)),-rd+.015+.002*j,y+(.05+.11*w)*math.sin(t)*(1+.35*math.sin(5*t+c))) for t in np.linspace(0,2*math.pi,18,endpoint=False)],[(0,0)]*18,[(.10,.26,.15),(.90,.84,.70),(.14,.30,.17),(.50,.12,.08)][j])
    F.rect('timber',a0,a1,0,z+.02,fz+.02,wd);F.h('timber',a0,a1,.05,fz+.03,.18,.12,lc)
    zl={'oo':zt,'naka':fz+(zt-fz)*.76,'ko':fz+(zt-fz)*.5}[kind];lattice(F,a0+.04,a1-.04,fz+.05,zl,.05,lc,.15 if kind=='oo' else .135,.062 if kind=='oo' else .048,3 if kind=='oo' else 2)
    if kind!='oo':F.h('timber',a0,a1,.05,zl,.10,.09,lc)
    for i in range(1,max(2,round((a1-a0)/2.0))):F.v('timber',a0+(a1-a0)*i/max(2,round((a1-a0)/2.0)),.05,z,zt,.13,.13,lc)
    for i in range(1,nb,2 if kind=='oo' else 3):andon(F,a0+(a1-a0)*i/nb,-1.7,fz,.85,.16)
    mark(F,(a0+a1)/2,1.6,z)
    if kind=='oo':HARI.append([*F.P((a0+a1)/2+1.2,4.3,z),*F.P((a0+a1)/2-.4,-2,z+1.75)])
    if kind!='ko':mark(F,(e0+e1)/2,1.6,z)
    # remaining ground floor: close lattice over paper
    for s0,s1 in((0,min(a0,e0)),(max(a1,e1),l)):
        if s1-s0>.5:
            F.rect('timber',s0,s1,0,z,z+.9,wd);F.rect('shoji',s0,s1,-.04,z+.9,zt,(.55,.44,.30),.8);lattice(F,s0+.05,s1-.05,z+.9,zt,.03,wd,.10,.032,2)
    n_=int((a1-a0-.5)/1.15)                                   # women behind the lattice, seated apart
    for i in range(n_):
        if r2.random()<.72:stand(F,a0+.25+(a1-a0-.5)*(i+.5)/n_+r2.uniform(-.15,.15),r2.uniform(-1.25,-.85),fz,'sit',r2.uniform(-.4,.4))
    for i in range(int(r2.choice([0,0,1,1,2,3],p=[.2,.15,.2,.15,.2,.1])) if kind!='ko' or r2.random()<.6 else 0):stand(F,a0+(a1-a0)*(.2+.28*i+r2.uniform(0,.12)),r2.uniform(1.25,1.6),z,'m',math.pi+r2.uniform(-.35,.35))
    if r2.random()<.55:stand(F,(e0+e1)/2+r2.uniform(-.5,.5),.55,z+.06,'keepup',r2.uniform(-.6,.6))
    pent(F,0,l,z+h1-.12,1.2,'kawara',rc);upper(F,0,l,z+h1+.12,top,wd,dk);upstairs(F,l,z+h1+.12);sl_=r2.choice([.42,.46,.50]);om_,zr_=gable(F,'kawara',0,l,0,-D1,top,sl_,rc,.95)
    if r2.random()<.38 and l>5:louvre(F,l*r2.uniform(.15,.7),om_,zr_,rc)
    if rng.random()<.5:tub(F,l*rng.uniform(.3,.7),-D1/2,zr_)
    if D-D1>6:                                              # wing + rear block
        b0=-D1;b1=-D;rw=min(6.5,(D-D1)*.55);ww=min(3.8,l*.32);t2=top-.35
        G=Fr(F.P(0,b1+rw,0)[:2],F.P(l,b1+rw,0)[:2],F.n);upper(G,0,l,z+h1,t2,wd,dk,False);G.rect('shoji',0,l,0,z+.6,z+h1-.4,(.6,.48,.33),.8);G.rect('timber',0,l,0,z-.2,z+.6,wd);G.rect('timber',0,l,0,z+h1-.4,z+h1,wd)
        for i in range(int(l/.95)+1):G.v('timber',min(i*.95,l),.03,z,z+h1,.07,.07,wd)
        for a in(0,l):G.side('shitami',a,-rw,0,z-1.2,t2,(.8,.76,.72),.5)
        G.rect('shitami',0,l,-rw,z-1.2,t2,(.8,.76,.72),.5);rk=hue(np.array(TC));go,gzr=gable(G,'kawara',0,l,0,-rw,t2,r2.choice([.40,.44,.50]),rk,.55,.2,tiles=False);G_dry=r2.random()<.34 and l>5
        if G_dry:dryer(G,r2.uniform(.6,l-3.3),go,gzr)
        elif r2.random()<.3:louvre(G,l*r2.uniform(.2,.6),go,gzr,rk)
        wx=0 if flip else l-ww;zz=t2-.5
        for a in(wx,wx+ww):F.side('shoji' if (a==wx)==(not flip) else 'shitami',a,b1+rw,b0,z+.6,zz,(.6,.49,.34) if (a==wx)==(not flip) else (.8,.76,.72),.8);F.side('timber',a,b1+rw,b0,z-.2,z+.6,wd)
        inn=wx if not flip else wx+ww;sg=-1 if not flip else 1
        for i in range(int((b0-b1-rw)/.95)+1):y=b1+rw+i*.95;beam('timber',F.P(inn+sg*.03,y,z),F.P(inn+sg*.03,y,zz),.09,.09,dk,up=(F.d[0],F.d[1],0))
        for zq in(z+h1-.1,z+h1+.8):beam('timber',F.P(inn+sg*.08,b1+rw,zq),F.P(inn+sg*.08,b0,zq),.08,.12,dk)
        ru,rv=RUV['kawara'];c=wx+ww/2
        for s_,e_ in((wx-.35,1),(wx+ww+.35,-1)):face('kawara',[F.P(s_,b1+rw,zz-.12),F.P(s_,b0,zz-.12),F.P(c,b0,zz+.42*ww/2),F.P(c,b1+rw,zz+.42*ww/2)],[(0,0),((b0-b1-rw)/ru,0),((b0-b1-rw)/ru,ww/2/rv),(0,ww/2/rv)],rc)
        cx=(l-ww)/2 if not flip else ww+(l-ww)/2;cy=(b1+rw+b0)/2;x,y,_=F.P(cx,cy,0);cw,cd_=l-ww,b0-b1-rw;q=r2.random();ph_=rng.uniform(2.6,4.2)
        if q<.42 and cw>5.6 and cd_>6.5:kura(x,y+0*q,F.d,F.n,z);xx,yy,_=F.P(cx+cw*.36,cy+cd_*.36,0);well(xx,yy,z)
        elif q<.62 and cd_>4.5:well(x,y,z);laundry(Fr(F.P(cx-min(1.6,cw*.35),cy+1.6,0)[:2],F.P(cx+min(1.6,cw*.35),cy+1.6,0)[:2],F.n),0,min(3.2,cw*.7),0,z+2.0)
        else:
            pine(x,y,z,ph_)
            if q>.82 and cw>4:plan.tube(face,'stone',[(x-1.4,y,z),(x-1.4,y,z+.15),(x-1.4,y,z+.9),(x-1.4,y,z+1.0),(x-1.4,y,z+1.35),(x-1.4,y,z+1.4),(x-1.4,y,z+1.75)],[.3,.12,.11,.26,.2,.42,.05],(.62,.62,.58),8)
        shrub.append((x+1.2,y+.6,z+.35,.5));F.flat('soil',0,l,b1+rw,b0,z+.03,(.9,.9,.85),.4)
shrub=[];HARI=[];UP=[];crowd=[];SC=(.46,.44,.42)
def head_of(n):return math.atan2(-n[0],n[1])
def stand(F,a,o,z,kind,turn=0.):x,y,_=F.P(a,o,0);crowd.append([kind,x,y,z,head_of(F.n)+turn])
def put(f,F,a,o,z,flip=1):                               # place a people.B solid: its y looks out to the street
    d,n=-F.d*flip,F.n*flip;x0,y0,_=F.P(a,o,0)
    for m,p,c in f:face(m,[(x0+d[0]*x+n[0]*y,y0+d[1]*x+n[1]*y,z+h) for x,y,h in p],[(x*.6,(y+h)*.6) for x,y,h in p],c)
def cell(k,cloth):r,c=(k//8+(2 if cloth else 0)),k%8;e=.004;return c/8+e,(c+1)/8-e,1-(r+1)/4+e,1-r/4-e
def board(k,P,cloth=False,col=(1,1,1)):u0,u1,v0,v1=cell(k,cloth);face('sign',P,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],col)
def hung(F,k,a,z,cloth=False,w=.46,h=.92,o=.12):          # sign standing out from the front, read from both sides
    for e,(x,y) in((-.02,(o,o+w)),(.02,(o+w,o))):board(k,[F.P(a+e,x,z),F.P(a+e,y,z),F.P(a+e,y,z+h),F.P(a+e,x,z+h)],cloth)
    beam('timber',F.P(a,0,z+h+.03),F.P(a,o+w+.06,z+h+.03),.05,.05,DK)
    if not cloth:[beam('timber',F.P(a,q,z-.02),F.P(a,q,z+h+.02),.05,.04,DK) for q in(o,o+w)]
def noren_sign(F,k,a0,a1,o,z,h):
    n=max(1,round((a1-a0)/.62));w=(a1-a0)/n;F.h('bamboo',a0-.1,a1+.1,o,z+.02,.035,.035,(.8,.68,.42))
    for i in range(n):a=a0+w*i+.015;b=a+w-.03;board(k,[F.P(a,o+.05,z-h),F.P(b,o+.03,z-h),F.P(b,o,z),F.P(a,o,z)],True)
def upstairs(F,l,z):                                     # bedding aired on the rail, reed blinds, somebody at the rail
    q=r2.random()
    if q<.24:
        for _ in range(int(r2.integers(1,4))):
            a=r2.uniform(.5,max(.6,l-1.6));w=r2.uniform(.8,1.3);c=[(.52,.12,.12),(.16,.24,.42),(.66,.56,.40),(.22,.36,.30),(.70,.66,.60)][r2.integers(5)]
            for o,h in((.67,.62),(.57,.45)):F.rect('cloth',a,min(a+w,l-.1),o,z+.93-h,z+.93,c)
            F.flat('cloth',a,min(a+w,l-.1),.57,.67,z+.935,c)
    if r2.random()<.32:
        m=max(1,round(l/1.94));w=l/m
        for i in range(m):
            if r2.random()<.6:F.rect('bamboo',i*w+.1,(i+1)*w-.1,.09,z+1.15+r2.uniform(-.3,.25),z+2.05,(.66,.58,.36))
    if r2.random()<.20 and l>3:stand(F,r2.uniform(.6,l-.6),.36,z+.10,'w',r2.uniform(-.5,.5))
def kura(x,y,d,n,z,w=3.6,D=4.4):                         # plastered storehouse
    d,n=np.array(d,float),np.array(n,float);c=np.array([x,y]);F=Fr(c-d*w/2+n*D/2,c+d*w/2+n*D/2,n);h=r2.uniform(4.6,5.6);q=r2.uniform(.88,1.05);pl=(q,q*.98,q*.94)
    F.rect('shikkui',0,w,0,z,z+h,pl,.4);F.rect('shikkui',0,w,-D,z,z+h,pl,.4);[F.side('shikkui',a,-D,0,z,z+h,pl,.4) for a in(0,w)]
    for a0,a1,z0,z1 in((0,w,-.05,.75),):
        for o in(.02,-D-.02):F.rect('conc',a0,a1,o,z+z0,z+z1,(.42,.42,.42))
    F.rect('timber',w*.3,w*.7,.03,z+.1,z+2.1,DK);F.rect('conc',w*.36,w*.64,.03,z+h-1.5,z+h-.7,(.24,.24,.24));gable(F,'kawara',0,w,0,-D,z+h,.55,tuple(np.array(TC)*r2.uniform(.75,1.0)),.45,.35,'shikkui',pl)
def louvre(F,a,om,zr,rc):                                # raised smoke vent over the kitchen
    w=1.5
    for o in(-.5,.5):F.rect('timber',a,a+w,om+o,zr-.25,zr+.42,DK)
    for q in(a,a+w):F.side('timber',q,om-.5,om+.5,zr-.25,zr+.42,DK)
    gable(Fr(F.P(a,om+.5,0)[:2],F.P(a+w,om+.5,0)[:2],F.n),'kawara',0,w,0,-1.0,zr+.42,.42,rc,.22,.18,tiles=False)
def dryer(F,a,om,zr):                                    # rooftop drying platform with washing
    w,D=2.6,2.0;z=zr+.35
    for x in(a,a+w):
        for o in(om-D/2,om+D/2):F.v('timber',x,o,zr-1.0,z+1.0,.09,.09,MD)
    F.flat('timber',a-.1,a+w+.1,om-D/2-.1,om+D/2+.1,z,(.72,.64,.54));F.flat('timber',a-.1,a+w+.1,om-D/2-.1,om+D/2+.1,z-.06,MD)
    for o in(om-D/2,om+D/2):F.h('timber',a,a+w,o,z+.85,.05,.05,MD);F.h('timber',a,a+w,o,z+.45,.04,.04,MD)
    for x in(a,a+w):F.v('bamboo',x,om,z,z+2.0,.05,.05,(.7,.62,.38))
    laundry(F,a,a+w,om,z+1.95)
def laundry(F,a0,a1,o,z):
    F.h('bamboo',a0-.2,a1+.2,o,z,.045,.045,(.74,.66,.40));a=a0+.12
    while a<a1-.5:
        w=r2.uniform(.4,.8);w=min(w,a1-.1-a);h=r2.uniform(.6,1.25);c=[(.78,.76,.70),(.16,.22,.40),(.55,.20,.20),(.42,.50,.46),(.70,.56,.38),(.30,.34,.44)][r2.integers(6)];F.rect('cloth',a,a+w,o+.01,z-h,z,c);a+=w+r2.uniform(.08,.3)
def well(x,y,z):plan.tube(face,'timber',[(x,y,z),(x,y,z+.75)],[.58,.58],(.62,.52,.42),12);plan.tube(face,'water',[(x,y,z+.45),(x,y,z+.46)],[.55,.01],W3,12);[beam('timber',(x+q*.62,y,z),(x+q*.62,y,z+2.1),.10,.10,DK,up=(1,0,0)) for q in(-1,1)];beam('timber',(x-.75,y,z+2.1),(x+.75,y,z+2.1),.11,.12,DK);plan.tube(face,'timber',[(x+.95,y+.2,z),(x+.95,y+.2,z+.3)],[.15,.18],(.78,.64,.46),8)
def hue(rc,a=.07):q=r2.normal(0,a,3)*(1,.35,1);return tuple(np.clip(np.array(rc)*(1+q)*r2.uniform(.84,1.16),0,2))
def chaya(p,q,n,D,z,small=False,mt=None):
    """introducing teahouse: whole ground floor open to the street, hanging lanterns, blinds rolled above"""
    F=Fr(p,q,n);l=F.l;h1,h2=(2.75,2.5) if not small else (2.6,2.3);mt=mt or ('itabuki' if rng.random()<.45 else 'kawara');rc=tuple(np.array(TC if mt=='kawara' else (.80,.78,.74))*rng.uniform(.8,1.15));wd=tuple(np.array(MD)*rng.uniform(.7,1.1));dk=DK;top=shell(F,D,z,h1,h2,dk,wd,mt,rc,.42 if mt=='kawara' else .30);zt=z+h1-.42;fz=z+.45;dp=min(3.6,D-1);warm=(1.12,.98,.80)
    F.flat('stone',0,l,0,.85,z+.05,(.80,.68,.55),.5);F.flat('timber',0,l,-dp,-.55,fz,(1,.90,.76));F.rect('timber',0,l,-.55,z,fz,wd);F.flat('timber',0,l,-dp,0,zt,MD);F.rect('timber',0,l,0,zt,z+h1,dk);F.rect('hall',0,l,-dp,fz,zt,warm,.5)
    for a in(.03,l-.03):F.side('hall',a,-dp,0,z,zt,warm,.5)
    m=max(2,round(l/1.94))
    for i in range(m+1):F.v('timber',min(max(i*l/m,.07),l-.07),.04,z,zt+.05,.13,.13,dk)
    for i in range(m):
        a,b=i*l/m+.12,(i+1)*l/m-.12
        if i%2==0:
            F.rect('shoji',a,b,-dp+.03,fz,zt-.25,(1.0,.84,.6),.8)
            for j in range(5):F.v('timber',a+(b-a)*j/4,-dp+.06,fz,zt-.25,.03,.03,wd)
            for t in(0,.33,.66,1):F.h('timber',a,b,-dp+.06,fz+(zt-.25-fz)*t,.03,.03,wd)
        else:F.rect('cloth',a+.2,b-.2,-dp+.03,fz+.5,zt-.4,CL[rng.integers(5)])
    andon(F,l*.3,-1.5,fz,.75);beam('stone',F.P(l*.4,-.2,z+.15),F.P(l*.6,-.2,z+.15),.4,.2,(.8,.78,.74),caps=True)
    noren(F,.12,l-.12,.06,zt+.0,.42,CL[rng.integers(5)],max(4,round(l/.7)))
    n_=max(3,round(l/1.15))
    for i in range(n_):x,y,_=F.P(l*(i+.5)/n_,.80,0);lantern(x,y,zt-.24)
    rc=hue(rc,.05);pent(F,0,l,z+h1-.05,1.05,mt,rc);upper(F,0,l,z+h1+.12,top,wd,dk);upstairs(F,l,z+h1+.12);small or UP.append((F,l,z+h1+.22));om,zr=gable(F,mt,0,l,0,-D,top,.42 if mt=='kawara' else .30,rc,.8)
    for i in range(int(r2.integers(0,3))):stand(F,l*(.2+.3*i+r2.uniform(0,.12)),-.42,z+.01,'bench' if r2.random()<.75 else 'benchw',r2.uniform(-.3,.3))
    if r2.random()<.6:stand(F,l*r2.uniform(.55,.85),.45,z+.05,'maid' if r2.random()<.5 else 'w',r2.uniform(-.7,.7))
    if r2.random()<.5:stand(F,l*r2.uniform(.25,.75),-1.9,fz,'keep',r2.uniform(-.4,.4))
    if small and r2.random()<.45:hung(F,int(r2.choice([14,15,0])),.12,z+1.35,False,.42,.84)
    if rng.random()<.6:tub(F,l*rng.uniform(.3,.7),om,zr)
    barrels(F,.45 if rng.random()<.5 else l-.45,.55,z+.05);mark(F,l/2,1.5,z)
def shop(p,q,n,D,z,two=True,lat=False,tr=None):
    F=Fr(p,q,n);l=F.l;h1,h2=2.6,(2.2 if two else 0);mt='itabuki' if rng.random()<.6 else 'kawara';rc=tuple(np.array(TC if mt=='kawara' else (.72,.70,.66))*rng.uniform(.75,1.15));wd=tuple(np.array(MD)*rng.uniform(.6,1.1));dk=DK;top=shell(F,D,z,h1,h2,dk,wd,mt,rc,.4,two);zt=z+h1-.45;fz=z+.42
    ew=min(1.1,l*.35);warm=(1.0,.86,.68);F.rect('timber',0,l,0,zt,z+h1,dk)
    F.flat('timber',ew,l,-1.6,0,fz,(.95,.85,.72));F.rect('timber',ew,l,0,z-.1,fz,wd);F.rect('hall',0,l,-1.6,z,zt,warm,.5);F.flat('timber',0,l,-1.6,0,zt,MD)
    for a in(.03,l-.03):F.side('hall',a,-1.6,0,z,zt,warm,.5)
    for a in(.06,ew,l-.06):F.v('timber',a,.04,z,z+h1,.12,.12,dk)
    if lat:lattice(F,ew+.08,l-.1,fz,zt,.03,wd,.12,.04,2)
    elif tr is not None:put(town.goods(tr,l-ew-.3,r2),F,(ew+l)/2,0,fz)
    elif rng.random()<.6:
        for i in range(int((l-ew)/.6)):a=ew+.35+i*.6;beam('timber',F.P(a-.22,-.45,fz+.08),F.P(a+.22,-.45,fz+.08),.4,.14,(.9,.75,.55),caps=True);F.flat('cloth',a-.18,a+.18,-.62,-.28,fz+.17,[(.75,.55,.25),(.35,.45,.22),(.6,.2,.12),(.85,.82,.7)][rng.integers(4)])
    if tr is None:noren(F,.1,l-.1 if not lat else ew,.06,zt,.45,CL[rng.integers(5)],max(3,round((l if not lat else ew)/.5)))
    else:
        noren_sign(F,tr,.1,ew+.1 if r2.random()<.5 else l-.1,.07,zt,.72 if tr!=6 else 1.1)
        if tr==6 and l>3:F.rect('timber',ew,l,.02,z,zt,wd);lattice(F,ew+.1,l-.1,fz,zt,.05,wd,.11,.035,2)      # bathhouse front stays closed
        hung(F,tr,l-.14,z+1.15,False,.50,1.0)
        if r2.random()<.6:                                # lettered standing lantern
            a=ew*.5+.1;[board(tr,[F.P(a+x0,1.05+y0,z+.35),F.P(a+x1,1.05+y1,z+.35),F.P(a+x1,1.05+y1,z+1.05),F.P(a+x0,1.05+y0,z+1.05)],False,(1.9,1.9,1.8)) for (x0,y0),(x1,y1) in(((-.17,.17),(.17,.17)),((.17,.17),(.17,-.17)),((.17,-.17),(-.17,-.17)),((-.17,-.17),(-.17,.17)))];[F.v('timber',a+x,1.05+y,z,z+1.1,.03,.03,DK) for x in(-.18,.18) for y in(-.18,.18)];F.flat('timber',a-.22,a+.22,.83,1.27,z+1.11,DK)
        if tr!=6:stand(F,ew+(l-ew)*r2.uniform(.35,.65),-.95,fz,'keep',r2.uniform(-.4,.4))
        for i in range(int(r2.integers(0,3))):stand(F,ew+(l-ew)*(.2+.4*i+r2.uniform(-.1,.1)),r2.uniform(.6,.95),z,'m' if r2.random()<.6 else 'w',math.pi+r2.uniform(-.5,.5))
    if lat:
        if r2.random()<.5:stand(F,(ew+l)/2,-.9,fz,'sit',r2.uniform(-.4,.4))
        if r2.random()<.22:stand(F,l*.6,1.4,z,'m',math.pi+r2.uniform(-.4,.4))
    elif tr is None and not two and l>3.2 and r2.random()<.5:F.v('bamboo',.3,1.1,z,z+2.0,.05,.05,(.7,.62,.38));F.v('bamboo',l-.3,1.1,z,z+2.0,.05,.05,(.7,.62,.38));laundry(F,.3,l-.3,1.1,z+1.95)
    rc=hue(rc,.06)
    if two:pent(F,0,l,z+h1-.05,.8,mt,rc);upper(F,0,l,z+h1+.1,top,wd,dk,False)
    om_,zr_=gable(F,mt,0,l,0,-D,top,.4 if mt=='kawara' else .30,rc,.6,.2,tiles=two)
    if two and l>4.4 and r2.random()<.12:dryer(F,r2.uniform(.5,l-3.2),om_,zr_)
    if mt=='itabuki':                                     # stones hold the boards down
        for _ in range(int(l*1.4)):a,t=r2.uniform(.1,l-.1),r2.uniform(.12,.95);sg=r2.choice([-1,1]);x,y,zz=F.P(a,om_+sg*t*(D/2+.4),zr_-.30*t*(D/2)+.02);blob(x,y,zz,r2.uniform(.09,.15),(.60,.59,.56),.6,1,'stone')
    if rng.random()<.35 or lat:mark(F,l/2,1.2,z)
    if rng.random()<.2:barrels(F,l-.4,.5,z)
def pine(x,y,z,h):
    plan.tube(face,'timber',[(x,y,z-.2),(x+.25,y,z+h*.4),(x-.1,y+.15,z+h*.75),(x,y,z+h)],[.15,.12,.09,.04],(.45,.36,.30))
    for i in range(6):t=i*2.3;f=.45+.6*i/6;r=(1.15-f)*h*.55;blob(x+math.cos(t)*r,y+math.sin(t)*r,z+h*f,.32*h*(1.25-f)+.18,(.10,.19,.08),.38)
import bmesh
ICO={}
for sd in(1,2):bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sd,radius=1);ICO[sd]=(np.array([v.co[:] for v in bm.verts]),[[v.index for v in f.verts] for f in bm.faces]);bm.free()
def blob(x,y,z,r,col,sq=.85,sd=1,m='leaf'):
    iv,jf=ICO[sd];v=iv*(1+.20*np.sin(iv@rng.normal(0,3,3)+rng.uniform(0,6))+.12*np.sin(iv@rng.normal(0,6,3)))[:,None]*np.array([r,r,r*sq])+np.array([x,y,z]);Uv=np.stack([v[:,0]+v[:,2]*.5,v[:,1]+v[:,2]*.7],1)/2.2
    for f in jf:face(m,[tuple(v[i]) for i in f],[tuple(Uv[i]) for i in f],col)
def cherry(x,y,z,h):
    t0=rng.uniform(0,6);plan.tube(face,'timber',[(x,y,z-.1),(x+.08,y+.05,z+h*.28),(x,y,z+h*.45)],[.15,.12,.10],(.42,.33,.31))
    for i in range(6):
        t=t0+i*1.05;r=h*rng.uniform(.22,.36);zz=z+h*rng.uniform(.68,.95);tip=(x+math.cos(t)*r,y+math.sin(t)*r,zz);plan.tube(face,'timber',[(x,y,z+h*.40),(x+math.cos(t)*r*.5,y+math.sin(t)*r*.5,z+h*.6),tip],[.07,.05,.02],(.42,.33,.31),5)
        for j in range(5):
            cx,cy,cz=tip[0]+rng.normal(0,.36),tip[1]+rng.normal(0,.36),zz+rng.normal(0,.28);r=rng.uniform(.40,.64)
            X=rng.normal(size=(15,3));X/=np.linalg.norm(X,axis=1)[:,None];X*=(r*rng.uniform(.35,1.0,15))[:,None]
            for v in X:                                     # cards with a blossom spray
                u=rng.normal(size=3);u/=np.linalg.norm(u);e=np.cross(u,rng.normal(size=3));e/=np.linalg.norm(e);w=rng.uniform(.20,.33);u=u*w;e=e*w;p=np.array([cx,cy,cz])+v*(1,1,.8);q=rng.uniform(.84,1.0)*(.80+.20*(v[2]/r+1)/2);face('sakura',[tuple(p-u-e),tuple(p+u-e),tuple(p+u+e),tuple(p-u+e)],[(0,0),(1,0),(1,1),(0,1)],(q,q*.97,q*.98))
# ================= quarter
ST=(0,45*k,90*k);HF=2.17*k;NK=3*k;TH=7*k;names={(1,0):'江戸町一丁目',(1,1):'揚屋町',(1,2):'京町一丁目',(-1,0):'江戸町二丁目',(-1,1):'角町',(-1,2):'京町二丁目'}
def cut(l,lo,hi):
    o=[]
    while l>hi:x=rng.uniform(lo,hi);x=x if l-x>lo else l/2;o.append(x);l-=x
    return o+[l]
trade=[0];TRO=[int(x) for x in r2.permutation(16)]
stat=dict(oo=0,naka=0,ko=0,cha=0,shop=0,kashi=0)
def lot(a,b0,b1,na):return W(a,b0+.12),W(a,b1-.12),(U*na)
for sg,LN in((1,80*k),(-1,69*k)):
    n_naka=-V*sg
    for i,c in enumerate(ST):
        mix={'江戸町一丁目':3,'江戸町二丁目':2,'京町一丁目':1,'角町':1}.get(names[sg,i],0);labels.append([*W(c,sg*(NK+LN*.5)),PL+11,names[sg,i]])
        for sd in(-1,1):
            dep=20*k;fa=c+sd*HF;first=sg==-1 and i==0 and sd==-1
            if first:dep=14.67*k
            # teahouses on Nakanocho
            x0,x1=sorted((fa,fa+sd*dep))
            if i==0 and sd==-1:x0+=5.2*k if sg==1 else 0     # guard house stands by the gate
            y=x0
            for w in cut(x1-x0,4.2*k,6.2*k):
                chaya(W(y+.12,sg*NK),W(y+w-.12,sg*NK),n_naka,TH-.8,PL);stat['cha']+=1;y+=w
            # side street
            b=NK+TH+.4;end=NK+LN;q=b
            while end-q>2.4*k:
                r=end-q;kind='shop' if names[sg,i]=='揚屋町' else None
                if kind:w=rng.uniform(2.6,4.6)*k
                else:
                    if mix and q<b+35*k and rng.random()<.55 and r>14*k:kind='oo';mix-=1;w=rng.uniform(11,13)*k
                    elif rng.random()<(.5 if q<b+38*k else .22) and r>8*k:kind='naka';w=rng.uniform(6.6,8.6)*k
                    else:kind='ko';w=rng.uniform(3.8,5.4)*k
                if r-w<2.6*k:w=r
                p,q_,n=lot(fa,sg*q if sg>0 else -q-w,sg*q+w if sg>0 else -q,-sd)
                if kind=='shop':
                    trade[0]+=1;shop(p,q_,n,min(dep-.4,8.5*k*rng.uniform(.8,1)),PL,True,False,TRO[trade[0]%16])
                    if q+w<end-2:                           # back-street tenements and their alley
                        aa=fa+sd*11*k;shop(W(aa,sg*q+.05*sg),W(aa,sg*(q+w)-.05*sg),n,3*k,PL,False);aa=fa+sd*19.4*k
                        shop(W(aa,sg*q+.05*sg),W(aa,sg*(q+w)-.05*sg),-n,3*k,PL,False);stat['shop']+=2
                elif kind=='ko' and r2.random()<.16:trade[0]+=1;kind='shop';shop(p,q_,n,min(dep-.4,9.5*k),PL,True,False,TRO[trade[0]%16])
                else:girou(p,q_,n,dep-.35,PL,kind)
                stat[kind]+=1;q+=w
        # ward gate
        G=Fr(W(c-HF+.1,sg*(NK+.9)),W(c+HF-.1,sg*(NK+.9)),n_naka);l=G.l
        for a in(.2,l-.2):G.v('timber',a,0,PL-.2,PL+3.5,.26,.26,DK)
        G.h('timber',0,l,0,PL+3.1,.18,.26,DK);G.h('timber',.0,l,0,PL+2.6,.12,.12,DK);gable(Fr(G.P(0,.35,0)[:2],G.P(l,.35,0)[:2],G.n),'itabuki',0,l,0,-.7,PL+3.55,.45,(.7,.68,.64),.25,.2)
        for a in(.32,l-1.6):
            G.rect('timber',a,a+1.28,-.05,PL+.1,PL+2.5,MD)
            for t in(.12,1.2,2.4):G.h('timber',a,a+1.28,0,PL+t,.06,.10,DK)
        # 'tasoya' street lamps down the middle of the side street
        for b in np.arange(NK+12,NK+LN-4,17):
            x,y=W(c,sg*b);H=Fr((x-.5*U[0],y-.5*U[1]),(x+.5*U[0],y+.5*U[1]),n_naka);H.v('timber',.5,0,PL-.1,PL+1.15,.12,.12,DK);andon(H,.5,0,PL+1.1,.58,.19)
            gable(Fr(H.P(.22,.26,0)[:2],H.P(.78,.26,0)[:2],H.n),'itabuki',0,.56,0,-.52,PL+1.76,.6,(.6,.56,.5),.08,.08);lamp(x,y,PL)
            if int(b)%2:barrels(H,1.3,0,PL)
    # plank drains between back-to-back lots
    for i in(0,1):
        a=ST[i]+22.5*k;p,q=W(a,sg*NK),W(a,sg*(NK+LN));beam('water',(*p,PL-.02),(*q,PL-.02),.7,.08,W3)
        for o in(-.42,.42):beam('timber',(p[0]+U[0]*o,p[1]+U[1]*o,PL+.03),(q[0]+U[0]*o,q[1]+U[1]*o,PL+.03),.12,.12,DK)
# Fushimi-cho: small houses along the moat behind Edo-cho 2
a=-22.2*k;q=NK+2
while q<NK+66*k:w=rng.uniform(2.2,3.4)*k;shop(*[W(a+3.2*k,-q-w+.08),W(a+3.2*k,-q-.08),U],3.1*k,PL,True,True);stat['shop']+=1;q+=w
labels.append([*W(-18*k,-40*k),PL+8,'伏見町'])
def shrine(F,PL):
    F.flat('stone',-.5,3.1,-2.4,.7,PL+.35,(.6,.6,.58));F.rect('stone',-.5,3.1,.7,PL-.1,PL+.35,(.55,.55,.53))
    for s in(.1,2.5):F.v('lacquer',s,0,PL+.35,PL+2.4,.16,.16,W3);F.side('timber',s,-2,0,PL+.35,PL+2.4,MD)
    F.rect('timber',.1,2.5,-2,PL+.3,PL+2.4,MD);F.rect('timber',.1,2.5,-.5,PL+.35,PL+2.1,(.8,.68,.52));lattice(F,.3,2.3,PL+.7,PL+2.0,-.46,DK,.11,.03);F.h('lacquer',0,2.6,.03,PL+2.3,.16,.18,W3);gable(F,'kawara',0,2.6,.2,-2.2,PL+2.45,.6,TC,.5,.4)
# kashi rows
for sg,bs,D in((1,(83+4.5)*k,5.6*k),(-1,(72+5.5)*k,5*k)):
    a=-15*k
    while a<105*k:
        w=rng.uniform(1.7,2.7)*k;two=rng.random()<.55
        if min(abs(a+w/2-c) for c in ST)>1.0*k or True:shop(W(a+.06,sg*bs),W(a+w-.06,sg*bs),-V*sg,D,PL,two,True);stat['kashi']+=1
        a+=w
    labels.append([*W(68*k,sg*(bs+2*k)),PL+8,'浄念河岸（西河岸）' if sg>0 else '羅生門河岸'])
    for a in(-19.5*k,111*k):                                 # corner inari; names as written on the plan
        labels.append([*W(a,sg*(bs+D*.62)),PL+5,{(1,0):'榎本稲荷',(1,1):'開運稲荷',(-1,0):'明石稲荷',(-1,1):'九郎助稲荷'}[sg,int(a>0)]])
        x,y=W(a,sg*(bs+1.5));plan.torii(face,x,y,PL,U,2.2,(1.1,1,1));F=Fr(W(a-1.3,sg*(bs+D*.62)),W(a+1.3,sg*(bs+D*.62)),-V*sg)
        shrine(F,PL)
        foot.append([F.P(-.3,.3,0)[:2],F.P(2.9,.3,0)[:2],F.P(2.9,-2.3,0)[:2],F.P(-.3,-2.3,0)[:2]]);pine(*W(a+3,sg*(bs+D*.7)),PL,4.5);x,y,_=F.P(-.5,.9,0);lantern(x,y,PL+1.6,.17,.25);F.v('timber',-.5,.9,PL,PL+1.9,.07,.07,DK);lamp(x,y,PL)
        x,y=W(a+2.6,sg*(bs+.8));plan.tube(face,'stone',[(x,y,PL-.1),(x,y,PL+.75)],[.6,.6],(.6,.6,.57),12)
# ================= Nakanocho: cherry row with low bamboo fence, only planted for the season
gaps=[(c-HF-1.2,c+HF+1.2) for c in ST];a=-19.5*k;runs=[];cur=a
for g0,g1 in gaps:runs.append((cur,g0));cur=g1
runs.append((cur,109.5*k));nt=0
for r0,r1 in runs:
    for x in np.arange(r0+1.4,r1-1,3.05):cherry(*W(x+rng.uniform(-.3,.3),rng.uniform(-.25,.25)),PL,rng.uniform(4.0,5.2));nt+=1
    for x in np.arange(r0+.7,r1-.4,.62):
        q=rng.random();blob(*W(x,rng.uniform(-.45,.45)),PL+.30,rng.uniform(.26,.42),(.95,.22,.30) if q<.16 else (.92,.62,.70) if q<.28 else (.20,.32,.12),.8)
    e=1.05
    for (a0_,b0_),(a1_,b1_) in(((r0,-e),(r1,-e)),((r1,-e),(r1,e)),((r1,e),(r0,e)),((r0,e),(r0,-e))):
        p,q=np.array(W(a0_,b0_)),np.array(W(a1_,b1_));l=np.hypot(*(q-p))
        for zz in(.22,.52,.80):beam('bamboo',(*p,PL+zz),(*q,PL+zz),.05,.05,(.62,.70,.34))
        for i in range(int(l/.5)+1):c=p+(q-p)*min(i*.5/l,1);beam('bamboo',(*c,PL-.05),(*c,PL+.92),.04 if i%4 else .075,.04 if i%4 else .075,(.60,.68,.34),up=(1,0,0))
    foot.append([W(r0,-e),W(r1,-e),W(r1,e),W(r0,e)])
    for x in np.arange(r0+5,r1-2,12.2):
        for s_ in(-1,1):
            px_,py_=W(x,s_*1.45);H=Fr((px_-.5*U[0],py_-.5*U[1]),(px_+.5*U[0],py_+.5*U[1]),V*s_);H.v('timber',.5,0,PL-.1,PL+1.25,.10,.10,DK);andon(H,.5,0,PL+1.2,.55,.17);H.flat('timber',.24,.76,-.26,.26,PL+1.80,DK);lamp(px_,py_,PL)
labels.append([*W(45*k,0),PL+9,'仲之町'])
# ================= great gate, guard houses, fence and moat
ga=-22.6*k;G=Fr(W(ga,-2.5*k),W(ga,2.5*k),-U);l=G.l;gw=2.0*k;c=l/2
for s in(-1,1):
    G.v('timber',c+s*gw,0,PL-.3,PL+4.3,.42,.42,(.30,.24,.22));G.v('timber',c+s*gw,-1.5,PL-.3,PL+3.2,.26,.26,DK);beam('timber',G.P(c+s*gw,0,PL+2.9),G.P(c+s*gw,-1.5,PL+2.9),.16,.2,DK);beam('timber',G.P(c+s*gw,0,PL+.7),G.P(c+s*gw,-1.5,PL+.7),.14,.16,DK)
    a0_,a1_=(c+s*gw+.21,l) if s>0 else (0,c-gw-.21);G.rect('timber',a0_,a1_,0,PL,PL+2.6,DK);G.h('timber',a0_,a1_,0,PL+2.7,.3,.10,MD)
    # leaf standing open, studded
    H=Fr(G.P(c+s*(gw-.2),-.2,0)[:2],G.P(c+s*(gw-.2),-2.6,0)[:2],G.d*(-s));H.rect('timber',0,H.l,.0,PL+.12,PL+3.5,(.34,.27,.24));H.rect('timber',0,H.l,-.09,PL+.12,PL+3.5,DK)
    for z_ in(.35,1.3,2.3,3.3):H.h('iron',0,H.l,.03,PL+z_,.03,.12,(1.6,1.5,1.4))
    for i in range(1,6):
        for z_ in(.35,1.3,2.3,3.3):H.h('iron',H.l*i/6-.04,H.l*i/6+.04,.06,PL+z_,.05,.08,(2,1.9,1.8))
    x,y,_=G.P(c+s*(gw+.55),.45,0);lantern(x,y,PL+2.35,.30,.46);lamp(x,y,PL)
    foot.append([G.P(c+s*(gw-.25),.25,0)[:2],G.P(c+s*l*.5,.25,0)[:2],G.P(c+s*l*.5,-.3,0)[:2],G.P(c+s*(gw-.25),-.3,0)[:2]])
G.h('timber',c-gw-.9,c+gw+.9,0,PL+4.05,.34,.44,(.32,.26,.23));G.h('timber',c-gw-.4,c+gw+.4,0,PL+3.55,.20,.22,DK)
gable(Fr(G.P(c-gw-1,.95,0)[:2],G.P(c+gw+1,.95,0)[:2],G.n),'itabuki',0,2*gw+2,0,-1.9,PL+4.45,.42,(.74,.72,.68),.35,.35);labels.append([*W(ga,0),PL+8,'大門'])
for sg,nm in((1,'四郎兵衛会所'),(-1,'面番所')):                # right and left on entering
    a0_=-21.6*k
    if sg>0:shop(W(a0_,sg*NK),W(a0_+4.6*k,sg*NK),-V*sg,4*k,PL,False,True)
    else:shop(W(a0_-.6*k,-NK),W(a0_+2.9*k,-NK) ,V,1.1*k,PL,False,True)
    labels.append([*W(a0_+2*k,sg*4.5*k),PL+5.5,nm])
def fence(a0_,b0_,a1_,b1_):
    p,q=np.array(W(a0_,b0_)),np.array(W(a1_,b1_));n=np.array([(q-p)[1],-(q-p)[0]]);F=Fr(p,q,n);F.rect('timber',0,F.l,0,PL-.2,PL+2.2,(.25,.21,.20));F.rect('timber',0,F.l,-.06,PL-.2,PL+2.2,(.30,.25,.23));F.h('timber',0,F.l,-.03,PL+2.25,.22,.08,DK)
    for i in range(int(F.l/1.9)+1):F.v('timber',min(i*1.9,F.l),-.1,PL-.2,PL+2.2,.11,.11,DK)
    for i in range(int(F.l/.24)):beam('timber',F.P(i*.24+.1,-.03,PL+2.28),F.P(i*.24+.1,.10,PL+2.55),.035,.035,DK)
    foot.append([F.P(0,.3,0)[:2],F.P(F.l,.3,0)[:2],F.P(F.l,-.4,0)[:2],F.P(0,-.4,0)[:2]])
i_=.5;fence(A0+i_,2.5*k,A0+i_,B1-i_);fence(A0+i_,B0+i_,A0+i_,-2.5*k);fence(A0+i_,B1-i_,A1-i_,B1-i_);fence(A0+i_,B0+i_,A1-i_,B0+i_);fence(A1-i_,B0+i_,A1-i_,B1-i_)
def quad(m,P,z,col=W3,s=.2):face(m,[(*W(*p),z) for p in P],[(p[0]*s,p[1]*s) for p in P],col)
o=MO
for P in([(A0-o,5),(A0,5),(A0,B1+o),(A0-o,B1+o)],[(A0-o,B0-o),(A0,B0-o),(A0,-5),(A0-o,-5)],[(A1,B0-o),(A1+o,B0-o),(A1+o,B1+o),(A1,B1+o)],[(A0,B1),(A1,B1),(A1,B1+o),(A0,B1+o)],[(A0,B0-o),(A1,B0-o),(A1,B0),(A0,B0)]):
    quad('water',P,WL);foot.append([W(*p) for p in P])
def wall(a0_,b0_,a1_,b1_,zt):
    p,q=np.array(W(a0_,b0_)),np.array(W(a1_,b1_));F=Fr(p,q,(1,0) if abs(U@(q-p))<abs(V@(q-p)) else (0,1));F.rect('timber',0,F.l,0,-.3,zt,(.42,.38,.34));F.h('timber',0,F.l,0,zt,.25,.16,MD)
    for i in range(int(F.l/1.2)+1):F.v('timber',min(i*1.2,F.l),0,-.3,zt+.05,.22,.22,(.40,.35,.31))
for a_,z_ in((A0,PL),(A0-o,PL-.7),(A1,PL),(A1+o,FL+.2)):
    if a_<0:wall(a_,5,a_,B1+(o if a_<A0 else 0),z_);wall(a_,B0-(o if a_<A0 else 0),a_,-5,z_)
    else:wall(a_,B0-(o if a_>A1 else 0),a_,B1+(o if a_>A1 else 0),z_)
for b_,z_ in((B0,PL),(B1,PL),(B0-o,FL+.2),(B1+o,FL+.2)):e=o if b_<B0 or b_>B1 else 0;wall(A0-e,b_,A1+e,b_,z_)
for b_ in(-5,5):wall(A0-o,b_,A0,b_,PL)
for a_,b_,s_ in((20*k,B1,1),(66*k,B1,1),(35*k,B0,-1),(80*k,B0,-1)):    # small drawbridges, raised
    p=np.array(W(a_,b_));H=Fr(W(a_-.8,b_+s_*.35),W(a_+.8,b_+s_*.35),V*s_);H.rect('timber',0,1.6,0,PL-.1,PL+4.2,MD)
    for i in range(5):H.h('timber',0,1.6,.05,PL+.3+i*.9,.06,.10,DK)
labels.append([*W(60*k,B1+o),3.5,'お歯黒どぶ'])
# ---- end of the street: Akiba lantern and fire tower
x,y=W(113.4*k,0);plan.tube(face,'stone',[(x,y,PL-.1),(x,y,PL+.5),(x,y,PL+.5),(x,y,PL+1.0)],[1.5,1.5,1.05,1.05],(.62,.61,.58),8);plan.tube(face,'gold',[(x,y,PL+1),(x,y,PL+1.3),(x,y,PL+3.0),(x,y,PL+3.3)],[.55,.26,.24,.6],(.45,.42,.36),12);plan.tube(face,'shoji',[(x,y,PL+3.3),(x,y,PL+4.0)],[.45,.45],(1.1,.95,.7),6);plan.tube(face,'gold',[(x,y,PL+4.0),(x,y,PL+4.05),(x,y,PL+4.5),(x,y,PL+4.95)],[.5,.95,.25,.05],(.42,.40,.35),6);lamp(x,y,PL+1.5);foot.append([W(112.8*k,-1.3),W(114*k,-1.3),W(114*k,1.3),W(112.8*k,1.3)]);labels.append([x,y,PL+7,'水道尻'])
x,y=W(114*k,9);tw=lambda i,z:(x+(1.25-.055*z)*(1,-1,-1,1)[i],y+(1.25-.055*z)*(1,1,-1,-1)[i],PL+z)
for i in range(4):
    beam('timber',tw(i,-.2),tw(i,10.5),.22,.22,MD,up=(1,0,0))
    for z in np.arange(1.2,10,2.1):beam('timber',tw(i,z),tw((i+1)%4,z),.12,.14,MD);beam('timber',tw(i,z),tw((i+1)%4,min(z+2.1,10)),.07,.09,MD)
T=Fr((x-1.15,y+1.15),(x+1.15,y+1.15),(0,1));T.flat('timber',-.2,2.5,-2.5,.2,PL+8.4,MD);[T.h('timber',-.2,2.5,q,PL+9.3,.07,.08,DK) for q in(.2,-2.5)];gable(T,'itabuki',0,2.3,.1,-2.4,PL+10.5,.5,(.7,.68,.64),.4,.4);plan.tube(face,'gold',[(x,y,PL+9.3),(x,y,PL+9.4),(x,y,PL+9.95)],[.3,.29,.14],(.4,.42,.36),10);foot.append([(x-1.3,y-1.3),(x+1.3,y-1.3),(x+1.3,y+1.3),(x-1.3,y+1.3)])
# ================= approach: teahouses along the S road, notice board, willow, embankment stalls
for sd in(-1,1):
    s=6.
    while s<RS[-1]-22:
        w=rng.uniform(6,8.4);f=lambda t:np.array([np.interp(t,RS,RD[:,0]),np.interp(t,RS,RD[:,1])]);c0,c1=f(s),f(s+w);t=(c1-c0)/np.hypot(*(c1-c0));n=np.array([-t[1],t[0]])*sd;p,q=c0+n*4.4+t*.15,c1+n*4.4-t*.15;wn=-(U*n[0]+V*n[1])
        bend=np.cross(f(min(s+w+6,RS[-1]))-c1,c1-c0)*sd;w_=w
        if np.hypot(*(q-p))>3.5 and r2.random()<.34:trade[0]+=1;shop(W(*p),W(*q),wn,6.2,float(roadz(s+w/2)),True,False,TRO[trade[0]%16]);stat['shop']+=1
        elif np.hypot(*(q-p))>3.5:chaya(W(*p),W(*q),wn,6.2,float(roadz(s+w/2)),True,'itabuki' if rng.random()<.7 else 'kawara');stat['cha']+=1
        s+=w+1.1+(2.2 if bend<0 else 0)
labels.append([*W(-98,-37),PL+9,'五十間道'])
xw,yw=W(-149,-46);plan.willow(face,xw,yw,hz(-149,-46),6.2,np.random.default_rng(4));labels.append([xw,yw,DT+8,'見返り柳'])
F=Fr(W(-150.5,-27.5),W(-150.5,-23.5),-U);z=hz(-150.5,-25)
for a in(.2,F.l-.2):F.v('timber',a,0,z-.6,z+3.1,.16,.16,DK)
F.rect('timber',.1,F.l-.1,0,z+1.1,z+2.7,(.95,.82,.64));gable(Fr(F.P(0,.4,0)[:2],F.P(F.l,.4,0)[:2],F.n),'itabuki',0,F.l,0,-.8,z+3.05,.4,(.7,.68,.64),.2,.2)
for i in range(3):F.rect('paper',.35+i*1.15,1.3+i*1.15,.02,z+1.4,z+2.5,(.95,.9,.8))
labels.append([*W(-150.5,-25.5),z+4.5,'高札場'])
_st=rng.bit_generator.state                              # keep everything built after this exactly as it was
xs,ys=W(-140.5,-30.6);z=hz(-140.5,-29);plan.torii(face,xs,ys,z,U,2.0,(1.1,1,1));F=Fr(W(-141.8,-27.6),W(-139.2,-27.6),-V);shrine(F,z);foot.append([F.P(-.5,3.3,0)[:2],F.P(3.1,3.3,0)[:2],F.P(3.1,-2.3,0)[:2],F.P(-.5,-2.3,0)[:2]]);labels.append([*W(-140.5,-27.6),z+5,'吉徳稲荷']);rng.bit_generator.state=_st
labels.append([*W(-136,-38.5),DT+5,'衣紋坂']);labels.append([*W(-29,0),PL+6.5,'待合の辻'])
labels.append([*W(-158,60),DT+6,'日本堤']);labels.append([*W(-178,-70),4,'山谷堀']);labels.append([*W(200,250),7,'浅草田圃'])
for b in list(np.arange(-330,-60,23))+list(np.arange(-5,330,23)):   # reed-screen stalls on the bank
    if rng.random()<.3:continue
    for sd in((-1,1) if rng.random()<.4 else (1,)):
        a=-158+sd*4.6;l=rng.uniform(3.5,5.5);F=Fr(W(a,b),W(a,b+l),-U*sd);F.flat('bamboo',-.2,l+.2,-1.9,.5,DT+2.2,(.70,.58,.36));face('bamboo',[F.P(-.2,.5,DT+2.15),F.P(l+.2,.5,DT+2.15),F.P(l+.2,-1.9,DT+2.45),F.P(-.2,-1.9,DT+2.45)],[(0,0),(3,0),(3,2),(0,2)],(.72,.60,.38));F.rect('bamboo',0,l,-1.8,DT-.4,DT+2.3,(.62,.51,.32))
        for x_ in np.linspace(0,l,4):F.v('bamboo',x_,.4,DT-.2,DT+2.2,.07,.07,(.6,.5,.3));F.v('bamboo',x_,-1.75,DT-.8,DT+2.3,.07,.07,(.6,.5,.3))
        beam('timber',F.P(.4,-.5,DT+.42),F.P(l-.4,-.5,DT+.42),.6,.07,MD,caps=True);[F.v('timber',x_,-.5,DT-.1,DT+.42,.08,.08,DK) for x_ in(.6,l-.6)]
        x,y,_=F.P(l/2,.42,0);lantern(x,y,DT+1.8);foot.append([F.P(0,.2,0)[:2],F.P(l,.2,0)[:2],F.P(l,-1.8,0)[:2],F.P(0,-1.8,0)[:2]])
        if rng.random()<.6:lamp(x,y,DT)
def loose(f,a,b,z,h,R=None):
    c=np.array(W(a,b));n=np.array([-math.sin(h),math.cos(h)]);F=Fr(c-np.array([n[1],-n[0]])*.5,c+np.array([n[1],-n[0]])*.5,n);put(f,F,.5,0,z)
    if R:foot.append([F.P(.5-R[0],-R[1],0)[:2],F.P(.5+R[0],-R[1],0)[:2],F.P(.5+R[0],R[1],0)[:2],F.P(.5-R[0],R[1],0)[:2]])
    return F
hU=head_of(U);hV=head_of(V)
for i,(a,b,h) in enumerate([(-54,4.2,hU+.3),(-52,-7.9,hU-.2),(-56.5,-9.4,hU-.25)]):loose(town.kago(),a,b,hz(a,b)+.02,h,(.5,1.6));x,y=W(a+(-1.5 if i else 1.6),b+1.3);crowd.append(['m',x,y,hz(a,b),h+2])
for i,(a,b,sg) in enumerate([(45*k+3.1,NK+18,-1),(45*k-3.1,NK+52,1),(45*k+3.1,NK+95,-1),(ST[2]-3.1,-NK-40,1),(ST[1]-3.1,-NK-66,1),(3.1,-NK-100,-1),(-3.1,NK+118,1)]):
    F=loose(town.stall(r2,i),a,b,PL,head_of(U*sg),(1.0,.5));lx,ly,_=F.P(1.4,.5,0);lamp(lx,ly,PL)
    x,y,_=F.P(.5,-.62,0);crowd.append(['m',x,y,PL,head_of(U*sg)])
    for q in range(int(r2.integers(1,3))):x,y,_=F.P(.15+.75*q,.80,0);crowd.append(['m',x,y,PL,head_of(-U*sg)+r2.uniform(-.2,.2)])
for a,b,h in((45*k-3.0,NK+30,hV),(ST[1]+3.0,-NK-30,hV+3.14),(-3,-NK-78,hV)):loose(town.cart(r2),a,b,PL,h,(.65,1.4))
# ---- walking loops in plan coordinates
LOOPS=[]
def loop(P,v,n,z=None,kinds='mmmmmmmwwly'):
    P=np.array(P,float);Q=[]
    for p,q in zip(P,np.roll(P,-1,0)):
        m=max(1,int(np.hypot(*(q-p))/.5));Q+=[p+(q-p)*i/m for i in range(m)]
    Q=np.array(Q)
    for _ in range(3):Q=(np.roll(Q,1,0)+Q+np.roll(Q,-1,0))/3
    Q=Q[::2];LL=float(np.hypot(*(np.roll(Q,-1,0)-Q).T).sum());s=np.sort(r2.uniform(0,LL,n));s=s[np.r_[True,np.diff(s)>1.7]] if n else s
    LOOPS.append(dict(q=Q,L=LL,v=v,w=[[kinds[r2.integers(len(kinds))],float(x)] for x in s]));return Q
def side_of(o):T=np.gradient(RD,axis=0);T/=np.hypot(*T.T)[:,None];return RD+np.stack([-T[:,1],T[:,0]],1)*o
i0=int(np.searchsorted(RS,RS[-1]-9))
loop([(0.,2.25),(90*k,2.25),(90*k,-2.25),(0.,-2.25)],.24,0);PROC=0
up_,dn_=side_of(1.5)[:i0],side_of(-1.5)[:i0];up_,dn_=(up_,dn_) if up_[0,1]>0 else (dn_,up_)
loop(list(up_[::-1])+[(-41.5,1.7),(-36.5,3.25),(110.9*k,3.25),(110.9*k,-3.25),(-36.5,-3.25),(-41.5,-1.7)]+list(dn_),1.12,92)
loop([(-20.3*k,-4.05),(111.6*k,-4.05),(111.6*k,4.05),(-20.3*k,4.05)],1.02,46,kinds='mmmmwwwt')
u2,d2_=side_of(2.75)[2:i0-1],side_of(-2.75)[2:i0-1];loop(list(u2)+list(d2_[::-1]),1.05,26)
for sg,LN in((1,80*k),(-1,69*k)):
    for i,c in enumerate(ST):
        e=NK+LN-1.2
        for o,v,n in((.95,1.0,17),(-1.85,.92,14)):loop([(c+o,sg*(NK+1.8)),(c+o,sg*e),(c-o,sg*e),(c-o,sg*(NK+1.8))],v,n,kinds='mmmmmwwly')
    b=sg*(NK+LN+2.1*k);loop([(-14*k,b-1.1),(105*k,b-1.1),(105*k,b+1.1),(-14*k,b+1.1)],.95,18,kinds='mmmmwy')
loop([(-159.6,-260),(-159.6,260),(-156.4,260),(-156.4,-260)],1.18,34,kinds='mmmmmyyw')
print('houses',stat,'cherry',nt,round(time.time()-t0,1),'s')
# ================= paddies: farmhouses, groves
nf=0
FARM=[(-330,-260),(-300,180),(-240,330),(260,-300),(340,-60),(300,330),(80,-330),(-60,330),(420,160),(150,420),(-420,30),(30,-460),(470,-280),(-90,-300)]
for fa_,fb_ in FARM:
    for j in range(int(rng.integers(2,5))):
        a,b=fa_+rng.uniform(-26,26)+j*4,fb_+rng.uniform(-26,26)+j*13;z=hz(a,b);t=rng.uniform(0,3.14);d=np.array([math.cos(t),math.sin(t)]);n=np.array([-d[1],d[0]]);c=np.array(W(a,b));l,D=rng.uniform(8,13),rng.uniform(5.5,7);F=Fr(c-d*l/2,c+d*l/2,n);top=shell(F,D,z,2.4,0,DK,MD,'thatch',W3,.9,False)
        F.rect('timber',0,l,0,z-.3,top,MD);F.rect('shoji',l*.3,l*.6,.03,z+.5,z+2.0,(.6,.5,.35),.8);gable(F,'thatch',0,l,0,-D,top,.95,(1.0,.92,.78),.8,.6);F.h('thatch',-.5,l+.5,-D/2,top+.475*D+.12,.7,.35,(.8,.72,.6));nf+=1
        for i in range(4):a_,b_=a+rng.uniform(-13,13),b+rng.uniform(-13,13);r=rng.uniform(1.6,3);x,y=W(a_,b_);g=hz(a_,b_);q=rng.uniform(.8,1.2);plan.tube(face,'timber',[(x,y,g-.2),(x,y,g+r*1.6)],[.2,.12],DK);[blob(x+rng.normal(0,.7),y+rng.normal(0,.7),g+r*(1.4+.5*e),r*(1-.2*e),(.17*q,.25*q,.10*q),.9,2) for e in(0,1)]
for _ in range(170):
    a,b=rng.uniform(-600,650),rng.uniform(-600,600)
    if A0-30<a<A1+20 and B0-20<b<B1+20 or -200<a<-20 and abs(b)<60 or abs(a+178)<8 or abs(a+158)<14:continue
    x,y=W(a,b);g=hz(a,b);r=rng.uniform(1.2,2.8);plan.tube(face,'timber',[(x,y,g-.2),(x,y,g+r*1.7)],[.2,.1],DK);q=rng.uniform(.8,1.3);[blob(x+rng.normal(0,r*.55),y+rng.normal(0,r*.55),g+r*rng.uniform(1.0,2.0),r*rng.uniform(.5,.8),(.20*q,.27*q,.11*q),.9,1) for e in range(5)]
for s in shrub:blob(*s,(.14,.24,.09))
quad('water',[(-182.4,-760),(-173.6,-760),(-173.6,760),(-182.4,760)],.95,s=.1);foot.append([W(-183,-760),W(-173,-760),W(-173,760),W(-183,760)])
# ================= terrain in plan coordinates
def lines(lo,hi,fine,edges,step):
    v=set(np.round(np.arange(lo,hi+.1,step),2))|{lo,hi}
    for a,b,s in fine:v={x for x in v if not a<x<b}|set(np.round(np.arange(a,b+.01,s),2))
    for e in edges:v={x for x in v if abs(x-e)>.45}|{e-.04,e+.04}
    return np.array(sorted(v))
E=[-750.,820.,-760.,760.]
la=lines(E[0],E[1],[(-190,-36,2.)],[A0-MO,A0,A1,A1+MO,-182.2,-173.8],12);lb=lines(E[2],E[3],[(-70,30,2.)],[B0-MO,B0,B1,B1+MO,-4.6,4.6],12)
AA,BB=np.meshgrid(la,lb);ZZ=height(AA,BB);uv=lambda a,b:((a-E[0])/(E[1]-E[0]),(b-E[2])/(E[3]-E[2]))
for i in range(len(lb)-1):
    for j in range(len(la)-1):q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)];face('eground',[(*W(la[b],lb[a]),float(ZZ[a,b])) for a,b in q[::-1]],[uv(la[b],lb[a]) for a,b in q[::-1]],W3)
print('terrain',ZZ.shape,round(time.time()-t0,1),'s')
# ---------- painted ground, 4096 px, rows run from b=-760 upwards in v (flipY off: v=1 is the first row)
N=4096;ga_=np.linspace(E[0],E[1],N,dtype=np.float32)[None,:];gb_=np.linspace(E[3],E[2],N,dtype=np.float32)[:,None]
def nz(c,amp):
    g=rng.normal(size=(c+2,c+2)).astype(np.float32);x=np.linspace(0,c,N);i=x.astype(int);f=(x-i).astype(np.float32);f=f*f*(3-2*f);h=g[:,i]*(1-f)+g[:,i+1]*f;return (h[i]*(1-f)[:,None]+h[i+1]*f[:,None])*amp
sh_a=ga_+nz(26,4)+.12*gb_;sh_b=gb_+nz(26,4)-.08*ga_
ca=np.floor(sh_a/27).astype(int);cb=np.floor(sh_b/13+ca*.37).astype(int);cid=(ca*7919+cb*104729)%997;tone=rng.random(997).astype(np.float32)[cid][...,None]
img=np.where(tone<.45,np.array([.40,.37,.23],np.float32)+tone*.12,np.where(tone<.75,np.array([.30,.37,.17],np.float32)+(tone-.45)*.15,np.array([.33,.29,.22],np.float32)+(tone-.75)*.1)).astype(np.float32)
wet=(tone>.88)[...,0];img[wet]=(.27,.30,.27);img=img*.62+np.array([.335,.345,.21],np.float32)*.38;img*=(1+.10*np.sin(sh_a*2*np.pi/1.5)*np.exp(-((tone[...,0]-.3)/.35)**2))[...,None].astype(np.float32)
ea=(sh_a/27)%1*27;eb=((sh_b/13+ca*.37)%1)*13;ridge=(np.minimum(ea,27-ea)<.55)|(np.minimum(eb,13-eb)<.5);img[ridge]=(.36,.41,.20)
soil=np.array([.56,.475,.365],np.float32)
d2=np.full((N,N),1e9,np.float32);ja=np.where((ga_[0]>-175)&(ga_[0]<-20))[0];jb=np.where((gb_[:,0]>-75)&(gb_[:,0]<35))[0];sub=np.ix_(jb,ja)
sa,sb=np.broadcast_to(ga_,(N,N))[sub],np.broadcast_to(gb_,(N,N))[sub];q=np.full(sa.shape,1e9,np.float32)
for p in RD:q=np.minimum(q,(sa-p[0])**2+(sb-p[1])**2)
d2[sub]=q;dr=np.sqrt(d2);w_=np.clip((13.5-dr)/2,0,1)[...,None];img=img*(1-w_)+soil*.97*w_
dd=np.abs(ga_+158)+nz(90,.35);w_=np.clip((13-dd)/1.5,0,1)[...,None]*np.array(1);img=img*(1-w_)+np.array([.31,.39,.17],np.float32)*w_;w_=np.clip((5.0-dd)/.8,0,1)[...,None];img=img*(1-w_)+soil*w_
inq=((ga_>=A0)&(ga_<=A1)&(gb_>=B0)&(gb_<=B1))|((ga_>A0-MO-1)&(ga_<A0+1)&(np.abs(gb_)<4.8));img[inq]=soil
nk=inq&(np.abs(gb_)<NK);img[nk]=soil*1.07;rim=((ga_>A0-MO-5)&(ga_<A1+MO+5)&(gb_>B0-MO-5)&(gb_<B1+MO+5))&~inq&(dr>12);img[rim]=np.array([.35,.38,.20])
img*=(1+nz(700,.05)+nz(160,.05)+nz(40,.04))[...,None]
def wrj(f,a):
    a=np.ascontiguousarray((np.clip(a,0,1)*255+.5).astype(np.uint8));o=oiio.ImageOutput.create(f);s=oiio.ImageSpec(a.shape[1],a.shape[0],3,'uint8');s.attribute('CompressionQuality',88);o.open(f,s);o.write_image(a);o.close()
wrj(A+'/tex/eground.jpg',img)
G_=1400;gl=np.zeros((G_,G_,3),np.float32)
def spot(x,y,R,col):
    a,b=L(x,y);px,py=(a-E[0])/(E[1]-E[0])*G_,(E[3]-b)/(E[3]-E[2])*G_;s=G_/(E[1]-E[0]);r=int(R*s*2.5)+1;x0,x1,y0,y1=int(px)-r,int(px)+r,int(py)-r,int(py)+r;yy,xx=np.mgrid[y0:y1,x0:x1];gl[y0:y1,x0:x1]+=np.exp(-((xx+.5-px)**2+(yy+.5-py)**2)/(2*(R*s/1.6)**2))[...,None]*np.array(col,np.float32)
for f in fronts:spot(f[0]+f[3]*.4,f[1]+f[4]*.4,4.0,(.62,.32,.12))
for f in lamps:spot(f[0],f[1],3.0,(.40,.22,.09))
wrj(A+'/tex/glow_edo.jpg',1-np.exp(-gl))
# ---------- walk mask, heights, scene data
S_=2560;mask=np.zeros((S_,S_),bool)
for P in foot:
    q=np.array([L(*p) for p in P]);q=np.stack([(q[:,0]-E[0])/(E[1]-E[0])*S_,(E[3]-q[:,1])/(E[3]-E[2])*S_],1)
    for y in range(max(int(q[:,1].min()),0),min(int(q[:,1].max())+1,S_)):
        xs=[]
        for a,b in zip(q,np.roll(q,-1,0)):
            if (a[1]<=y+.5)!=(b[1]<=y+.5):xs.append(a[0]+(y+.5-a[1])/(b[1]-a[1])*(b[0]-a[0]))
        xs.sort()
        for u,v in zip(xs[::2],xs[1::2]):mask[y,max(int(u+.5),0):max(int(v+.5),0)]=True
plan.save_mask(mask,A+'/tex/solid_edo.png')
HG=(700,700);ha,hb=np.meshgrid(np.linspace(E[0],E[1],HG[0]),np.linspace(E[3],E[2],HG[1]));hh=height(ha,hb);hh=np.where((ha>A0-MO-3)&(ha<A1+MO+3)&(hb>B0-MO-3)&(hb<B1+MO+3),PL,hh);np.array(np.round(hh*100),np.int16).tofile(A+'/edo_h.bin')
I=np.linalg.inv(np.stack([U,V],1));off=-I@plan.O;m=[I[0,0]/(E[1]-E[0]),I[0,1]/(E[1]-E[0]),(off[0]-E[0])/(E[1]-E[0]),-I[1,0]/(E[3]-E[2]),-I[1,1]/(E[3]-E[2]),(E[3]-off[1])/(E[3]-E[2])]
eye=lambda a,b,h:[*W(a,b),h]
# ---------- crowd: which figure, where; walkers follow closed loops
r3=np.random.default_rng(77);looks=[]                  # onlookers of the procession along both sides of Nakanocho, out of the way of the walkers
for sg in(-1,1):
    a=-19.*k
    while a<109*k:
        a+=r3.choice((.62,.70,.8,2.2,3.6),p=(.27,.25,.2,.18,.10));b_=sg*(4.72+r3.uniform(0,.30));x,y=W(a,b_);c_=((x-E[0])/(E[1]-E[0])*S_,(E[3]-y)/(E[3]-E[2])*S_);q_=max(1,int(.24/(E[1]-E[0])*S_)+1)
        if mask[int(c_[1])-q_:int(c_[1])+q_+1,int(c_[0])-q_:int(c_[0])+q_+1].any() or any(math.hypot(c[1]-x,c[2]-y)<.75 for c in crowd):continue
        looks.append(['m' if r3.random()<.70 else 'w',x,y,PL,head_of(V*-sg)+r3.uniform(-.35,.35)])
for F,l,z in UP:                                        # guests upstairs in the teahouses look down on it, as in Hiroshige's print
    if r3.random()<.72:
        a=r3.uniform(.6,1.6)
        for _ in range(int(r3.integers(1,5))):
            x,y,_z=F.P(a,.36,0)
            if a<l-.5 and not any(math.hypot(c[1]-x,c[2]-y)<.7 and abs(c[3]-z)<1 for c in crowd):looks.append(['m' if r3.random()<.72 else 'w',x,y,z,head_of(F.n)+r3.uniform(-.3,.3),3])
            a+=r3.uniform(.62,1.3)
bad=0
for G_ in LOOPS:
    for a,b in G_['q']:bad+=bool(mask[int((E[3]-b)/(E[3]-E[2])*S_),int((a-E[0])/(E[1]-E[0])*S_)])
from figures import CAST
TP=[c[0] for c in CAST];by={}
for i,t in enumerate(TP):by.setdefault(t,[]).append(i)
KM_=dict(m='m',w='w',l='lamp',y='yoke',t='maid',keepup='m');pick=lambda kd:int(r2.choice(by[KM_.get(kd,kd)]))
hx,hy=HARI[0][:2];crowd=[c for c in crowd if c[0]=='sit' or math.hypot(c[1]-hx,c[2]-hy)>4.6]
st=[[pick(c[0]),*[round(float(x),2) for x in c[1:]],1 if c[0]=='sit' else 0] for c in crowd];lps=[]
LK=[i for i in by['m'] if CAST[i][1]!='worker' and CAST[i][2].get('prop')!='hat'];st+=[[int(r3.choice(LK if c[0]=='m' else by['w'])),*[round(float(x),2) for x in c[1:5]],c[5] if len(c)>5 else 2] for c in looks]
for j,G_ in enumerate(LOOPS):
    Q=G_['q'];zz=height(Q[:,0],Q[:,1]);wq=np.array([W(*p) for p in Q]);w_=[[pick(kd),round(x,2)] for kd,x in G_['w']]
    if j==PROC:s0=50.;p0=by['pro'];w_=[[p0[0],s0+4.3,0],[p0[1],s0+2.3,.33],[p0[4],s0+2.3,-.33],[p0[2],s0,0],[p0[3],s0-.92,-.42],[p0[6],s0-2.5,0],[p0[5],s0-3.9,.12],*[[int(r3.choice(LK)),round(s0-6.4-i*1.05-r3.uniform(0,.3),2),(-.38,.34)[i%2]] for i in range(6)]]       # after the print of 1811: box lantern, two shinzo abreast, courtesan, umbrella, yarite, banto shinzo; last figure = metres to the right
    lps.append(dict(p=[[round(float(x),2),round(float(y),2),round(float(z),2)] for (x,y),z in zip(wq,zz)],v=G_['v'],w=w_,pro=int(j==PROC)))
def along(G_,s):
    P=np.array(G_['p']);D_=np.hypot(*(np.roll(P,-1,0)-P)[:,:2].T);c=np.r_[0,np.cumsum(D_)];s%=c[-1];i=int(np.searchsorted(c,s,'right')-1);i=min(i,len(P)-1);f=(s-c[i])/max(D_[i],1e-6);q=P[(i+1)%len(P)];d=P[(i+3)%len(P)]-P[i-1];return (*(P[i]+(q-P[i])*f),math.atan2(-d[0],d[1]))
META=[[round(float(x),4) for x in np.load(os.path.dirname(os.path.abspath(__file__))+f'/../data/figures/{i:02d}.npz')['meta']] for i in range(len(TP))]
def beside(p,o):return (p[0]+math.cos(p[3])*o,p[1]+math.sin(p[3])*o,p[2],p[3])
posed=[c[:5] for c in st]+[[t,*beside(along(G_,x),o[0] if o else 0),(x*1.7)%1,.55 if G_['pro'] else .84 if META[t][4] else 1.0] for G_ in lps for t,x,*o in G_['w']]
print('people',len(st),'standing/seated',sum(len(G_['w']) for G_ in lps),'walking, blocked path points',bad)
json.dump(dict(people=dict(tp=[[t,*m_] for t,m_ in zip(TP,META)],st=st,loops=lps),fronts=fronts,lamps=lamps,stats=stat,h=list(HG),m=[float(x) for x in m],labels=labels,hari=HARI,frame=dict(O=plan.O.tolist(),U=U.tolist(),V=V.tolist(),ken=k),ext=[E[1]-E[0],E[3]-E[2]]),open(A+'/edo.json','w'),ensure_ascii=False)
print('fronts',len(fronts),'lamps',len(lamps),round(time.time()-t0,1),'s')
export(M,'edo',posed)
