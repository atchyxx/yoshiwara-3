"""Frames, beams, roofs and shrine pieces for the present-day scene (from the Gion 3D scripts by the same hand)."""
from geo import *
import plan
rng=np.random.default_rng(1657);DK=(.36,.30,.27);MD=(.60,.51,.44)
def beam(m,a,b,w,h,col,up=(0,0,1),caps=False):
    a,b=np.array(a,float),np.array(b,float);t=b-a;l=np.linalg.norm(t)
    if l<1e-4:return
    t/=l;s=np.cross(t,up);n=np.linalg.norm(s);s=s/n if n>1e-5 else np.array([1.,0,0]);v=np.cross(s,t);s=s*w/2;v=v*h/2;o=float(rng.random());u=l/1.6
    A=[a-s-v,a+s-v,a+s+v,a-s+v];B=[p+(b-a) for p in A]
    for i in range(4):
        j=(i+1)%4;q=o+i*.17;tk=(w if i%2==0 else h)/.55;face(m,[tuple(A[i]),tuple(B[i]),tuple(B[j]),tuple(A[j])],[(o,q),(o+u,q),(o+u,q+tk),(o,q+tk)],col)
    if caps:
        for q in(A[::-1],B):face(m,[tuple(p) for p in q],[(o,o),(o+.05,o),(o+.05,o+.05),(o,o+.05)],col)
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
RUV={'metal':(3,3),'kawara':(3.2,2.6)}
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
def ring(F,a0,a1,o0,o1):return[F.P(a0,o0,0)[:2],F.P(a1,o0,0)[:2],F.P(a1,o1,0)[:2],F.P(a0,o1,0)[:2]]
def irimoya(F,a0,a1,oF,oB,ze,mt,col,ev=1.9,sl=.62,gw=.5,wc=(1,.95,.85),trim='vermil'):
    """hip-and-gable roof with a slight upward curve; ridge along a"""
    x0,x1,f,b=a0-ev,a1+ev,oF+ev,oB-ev;om=(oF+oB)/2;half=(f-b)/2;run=half*gw;zs=lambda t:ze+sl*half*(t*.72+t*t*.28)   # t 0 eave .. 1 ridge
    N_=8;ru,rv=(3.2,2.6) if mt=='kawara' else (3.,3.);T=[i/N_ for i in range(N_+1)];lift=lambda u,w:.42*max(0,(abs(u)-.55)/.45)**2*(1-w)
    def row(t):
        ins=min(t*half,run);return x0+ins,x1-ins
    for sg in(1,-1):
        for t0,t1 in zip(T,T[1:]):
            A0,A1=row(t0);B0,B1=row(t1);S=10
            for i in range(S):
                g=[]
                for (l_,r_,t) in((A0,A1,t0),(B0,B1,t1)):
                    for k in(i,i+1):u=k/S*2-1;g.append((l_+(r_-l_)*k/S,om+sg*half*(1-t),zs(t)+lift(u,t)))
                P=[g[0],g[1],g[3],g[2]];P=P if sg>0 else P[::-1];face(mt,[F.P(*p) for p in P],[(p[0]/ru,(half-abs(p[1]-om))*1.17/rv) for p in P],col)
    for sg,xe in((-1,x0),(1,x1)):                          # hips at the ends
        tg=run/half;K_=max(1,int(N_*tg))
        for k in range(K_):
            t0,t1=k/K_*tg,(k+1)/K_*tg;S=8
            for i in range(S):
                g=[]
                for t in(t0,t1):
                    h_=half*(1-t)
                    for j in(i,i+1):u=j/S*2-1;g.append((xe-sg*t*half,om+u*h_,zs(t)+lift(u,t)))
                P=[g[0],g[1],g[3],g[2]];P=P if sg<0 else P[::-1];face(mt,[F.P(*p) for p in P],[(p[1]/ru,abs(p[0]-xe)*1.17/rv) for p in P],col)
        xg=xe-sg*(run+.25);hg=half-run                      # gable triangle
        face('timber',[F.P(xg,om-hg,zs(tg)),F.P(xg,om+hg,zs(tg)),F.P(xg,om,zs(1)-.1)],[(0,0),(2,0),(1,1)],(.62,.50,.40))
        for q in(-1,1):beam(trim,F.P(xg+sg*.3,om+q*hg,zs(tg)-.05),F.P(xg+sg*.3,om,zs(1)-.1),.10,.34,W3)
        beam('gold',F.P(xg+sg*.36,om,zs(1)-.75),F.P(xg+sg*.36,om,zs(1)-.15),.34,.05,W3,up=F.up)
    F.h('kawara' if mt=='kawara' else 'timber',x0+run-.5,x1-run+.5,om,zs(1)+.18,.42,.55,np.array(col)*.8);
    F.flat('timber',x0+.1,x1-.1,b+.1,f-.1,ze-.06,(.60,.46,.36))
    n=int((x1-x0)/.42)
    for o in(f-.12,b+.12):
        for i in range(n+1):a=x0+.15+(x1-x0-.3)*i/n;sg=1 if o>om else -1;beam(trim,F.P(a,o,ze-.10+lift((a-x0)/(x1-x0)*2-1,0)*.8),F.P(a,o-sg*1.5,ze+.10),.10,.13,W3)
    for a in(x0+.12,x1-.12):
        for i in range(int((f-b)/.42)+1):o=b+.15+i*.42;sg=1 if a>(x0+x1)/2 else -1;beam(trim,F.P(a,o,ze-.10+lift((o-om)/half,0)*.8),F.P(a-sg*1.5,o,ze+.10),.10,.13,W3)
    return zs(1)
def frame(o,out):                                            # frame at the point o looking along `out`; a runs to the right of someone facing the front... from behind
    o=np.array(o,float);n=np.array(out,float);n/=np.hypot(*n);d=np.array((-n[1],n[0]));return Fr(o,o+d,n)
def rod(m,a,b,r0,r1,col,n=8,caps=True):                     # round bar in any direction
    a,b=np.array(a,float),np.array(b,float);t=b-a;l=np.linalg.norm(t);t/=l;s=np.cross(t,(0,0,1.) if abs(t[2])<.9 else (1.,0,0));s/=np.linalg.norm(s);v=np.cross(s,t);an=[i*2*math.pi/n for i in range(n+1)];A=[a+(s*math.cos(q)+v*math.sin(q))*r0 for q in an];B=[b+(s*math.cos(q)+v*math.sin(q))*r1 for q in an]
    for i in range(n):face(m,[tuple(A[i]),tuple(A[i+1]),tuple(B[i+1]),tuple(B[i])],[(i/n,0),((i+1)/n,0),((i+1)/n,l/1.6),(i/n,l/1.6)],col)
    if caps:
        for q in(A[:-1][::-1],B[:-1]):face(m,[tuple(p) for p in q],[(.5+.1*math.cos(w),.5+.1*math.sin(w)) for w in an[:-1]],col)
def pic(box,P,col=(1,1,1)):                                  # a cell of today.jpg (x0,y0,x1,y1 in sixteenths) on a quad given anticlockwise from lower left
    e=.03;u0,v0,u1,v1=(box[0]+e)/16,(box[1]+e)/16,(box[2]-e)/16,(box[3]-e)/16;face('today',P,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],col)
def put(name,m,at,sc,turn,col,tint=None):                    # a carved piece from kannon.py
    z=np.load(f'{H}/../data/stone/{name}.npz');v=z['v']*np.array(sc);c,s=math.cos(turn),math.sin(turn);V=np.stack([v[:,0]*c-v[:,1]*s+at[0],v[:,0]*s+v[:,1]*c+at[1],v[:,2]+at[2]],1);k=np.array([1.]*len(V)) if tint is None else tint(z['v'])
    for t in z['t']:face(m,[tuple(V[i]) for i in t],[(V[i,0]/1.1+V[i,1]/1.7,V[i,2]/1.1) for i in t],tuple(np.array(col)*k[t].mean()))
rl=np.random.default_rng(77)
def leaves(x,y,z,r,n,c,sq=.7,w0=.34):
    V=rl.normal(size=(n,3));V/=np.linalg.norm(V,axis=1)[:,None];V*=(r*rl.uniform(.35,1.05,n))[:,None]*np.array((1,1,sq))
    for v in V:
        o=v/(np.linalg.norm(v)+1e-6)+rl.normal(0,.6,3);o/=np.linalg.norm(o);u=np.cross(o,(0,0,1.)+rl.normal(0,.3,3));u/=np.linalg.norm(u);e=np.cross(o,u);w=w0*rl.uniform(.75,1.25);p=np.array((x,y,z))+v;q=(.70+.45*(v[2]/(r*sq)+1)/2)*rl.uniform(.82,1.15);u,e=u*w,e*w
        face('hakage',[tuple(p-u-e),tuple(p+u-e),tuple(p+u+e),tuple(p-u+e)],[(0,0),(1,0),(1,1),(0,1)],tuple(np.array(c)*q*1.9))
def tree(x,y,g,h,c=(.25,.36,.14),k=1.):
    """broad-leaved tree: trunk, spreading limbs, leaf cards"""
    bark=(.34,.29,.25);c=np.array(c)*rl.uniform(.85,1.15);l=rl.uniform(-.25,.25,2);f=np.array((x+l[0],y+l[1]));plan.tube(face,'rock',[(x,y,g-.3),(x+l[0]*.4,y+l[1]*.4,g+h*.2),(f[0],f[1],g+h*.42)],[h*.030,h*.022,h*.018],bark,9);a0=rl.uniform(0,6)
    for i in range(7):
        t=a0+i*.898+rl.uniform(-.2,.2);L=h*rl.uniform(.24,.36)*k;d=np.array((math.cos(t),math.sin(t)));z1=g+h*rl.uniform(.56,.68);z2=g+h*rl.uniform(.68,.90);m=f+d*L*.5;e=f+d*L;plan.tube(face,'rock',[(f[0],f[1],g+h*.38),(*m,z1),(*e,z2)],[h*.013,h*.009,.02],bark,5)
        for p,z in((m,z1+.3),(e,z2),(e+d*.4,z2-.4)):leaves(*(p+rl.normal(0,.2,2)),z,h*rl.uniform(.12,.16),15,c,.66,.30+.012*h)
    leaves(f[0],f[1],g+h*.86,h*.20,34,c,.6,.30+.012*h)
def shrub(x,y,g,r,c=(.22,.33,.12)):leaves(x,y,g+r*.55,r,int(26*r/.35),np.array(c)*rl.uniform(.8,1.2),.72,.14)
