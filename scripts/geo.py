"""Shared geometry helpers."""
import sys,os,json,math,time
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from conf import *
import numpy as np,bpy,OpenImageIO as oiio
from mathutils.geometry import tessellate_polygon
from mathutils import Vector
t0=time.time();D=H+'/../data';A=os.path.abspath(H+'/../web/assets');rng=np.random.default_rng(11)
S=json.load(open(D+'/scene.json'));dem=np.load(D+'/dem.npy');road=np.load(D+'/road.npy');bmask=np.load(D+'/bmask.npy');ph=oiio.ImageBuf(D+'/ortho.png').get_pixels(oiio.FLOAT)[...,:3]
X0,Y0=xy(LAT0,LON0);X1,Y1=xy(LAT1,LON1);PH,PW=ph.shape[:2];K=PW/(X1-X0)
def gz(x,y):
    u=np.clip((x-X0)/(X1-X0)*(dem.shape[1]-1),0,dem.shape[1]-1.001);v=np.clip((Y1-y)/(Y1-Y0)*(dem.shape[0]-1),0,dem.shape[0]-1.001)
    i=int(v);j=int(u);a=u-j;b=v-i
    return float((dem[i,j]*(1-a)+dem[i,j+1]*a)*(1-b)+(dem[i+1,j]*(1-a)+dem[i+1,j+1]*a)*b)
def pix(x,y):return min(max(int((Y1-y)*K),0),PH-1),min(max(int((x-X0)*K),0),PW-1)
isroad=lambda x,y:bool(road[pix(x,y)]);isb=lambda x,y:bool(bmask[pix(x,y)])
M={}
def face(m,pts,uv,col):
    b=M.setdefault(m,dict(v=[],u=[],c=[],n=[]));b['v']+=pts;b['u']+=uv;b['c']+=[(*col,1)]*len(pts);b['n'].append(len(pts))
W3=(1,1,1)
def box(m,c,ax,ay,hx,hy,z0,z1,col=W3,s=1,top=True,bot=False):
    P=[(c[0]+ax[0]*a*hx+ay[0]*b*hy,c[1]+ax[1]*a*hx+ay[1]*b*hy) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
    for i in range(4):
        p,q=P[i],P[(i+1)%4];l=(2*hx if i%2==0 else 2*hy)*s;face(m,[(*p,z0),(*q,z0),(*q,z1),(*p,z1)],[(0,0),(l,0),(l,(z1-z0)*s),(0,(z1-z0)*s)],col)
    if top:face(m,[(*p,z1) for p in P],[(0,0),(2*hx*s,0),(2*hx*s,2*hy*s),(0,2*hy*s)],col)
    if bot:face(m,[(*p,z0) for p in P[::-1]],[(0,0),(1,0),(1,1),(0,1)],col)
def tess(rs):
    f=[p for r in rs for p in r];return [[f[i] for i in t] for t in tessellate_polygon([[Vector((*p,0)) for p in r] for r in rs])]
def ccw(t):
    a=sum(t[i][0]*t[(i+1)%len(t)][1]-t[(i+1)%len(t)][0]*t[i][1] for i in range(len(t)));return t if a>0 else t[::-1]
def clip(P,n,c):          # keep n.p<=c
    o=[]
    for i in range(len(P)):
        p,q=P[i],P[(i+1)%len(P)];a=n[0]*p[0]+n[1]*p[1]-c;b=n[0]*q[0]+n[1]*q[1]-c
        if a<=0:o.append(p)
        if (a<0<b) or (b<0<a):t=a/(a-b);o.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
    return o
def obb(P):
    best=None;p=np.array(P)
    for i in range(len(p)):
        e=p[(i+1)%len(p)]-p[i];l=np.hypot(*e)
        if l<.3:continue
        e/=l;n=np.array([-e[1],e[0]]);a=p@e;b=p@n;ar=np.ptp(a)*np.ptp(b)
        if best is None or ar<best[0]:best=(ar,e,n,a.min(),a.max(),b.min(),b.max())
    return best
def offset(P,d):
    n=len(P);o=[]
    for i in range(n):
        a,b,c=np.array(P[i-1]),np.array(P[i]),np.array(P[(i+1)%n]);u=b-a;v=c-b;u/=np.hypot(*u)+1e-9;v/=np.hypot(*v)+1e-9
        m=np.array([u[1]+v[1],-u[0]-v[0]]);k=np.hypot(*m)
        o.append(tuple(b+m/k*min(d/max(k/2,.45),d*2)) if k>.1 else tuple(b))
    return o
def clean(r):
    o=[]
    for p in r:
        if not o or math.hypot(p[0]-o[-1][0],p[1]-o[-1][1])>.05:o.append(tuple(p))
    if len(o)>1 and math.hypot(o[0][0]-o[-1][0],o[0][1]-o[-1][1])<.05:o.pop()
    return o
area=lambda r:sum(r[i][0]*r[(i+1)%len(r)][1]-r[(i+1)%len(r)][0]*r[i][1] for i in range(len(r)))/2
def uvph(x,y):return((x-X0)/(X1-X0),(y-Y0)/(Y1-Y0))
def roofcol(P,h):
    lx,ly=(-.03*h,.2*h) if h>15 else (0,0);c=np.mean(P,0);q=[ph[pix(c[0]+(p[0]-c[0])*f+lx,c[1]+(p[1]-c[1])*f+ly)] for p in P for f in(.3,.6)]
    return np.median(np.array(q),0)
PALR=[(.93,.90,.84),(.86,.83,.77),(.80,.74,.66),(.72,.72,.72),(.95,.94,.92),(.66,.57,.49),(.78,.80,.80),(.60,.50,.42)]
PALA=[(.95,.94,.92),(.88,.82,.74),(.74,.62,.54),(.82,.82,.82),(.70,.54,.46),(.92,.88,.80)]
