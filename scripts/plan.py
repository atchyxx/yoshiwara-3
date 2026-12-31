"""Fit of the old plan (NDL 2542037, public domain) onto today's streets, plus shapes used by both periods.
Local metres (a,b): a runs from the great gate along Nakanocho, b points to Edo-cho 1-chome (north-west)."""
import math,numpy as np,OpenImageIO as oiio
KEN=1.937                                   # today's side streets are 87.2 m apart; the plan has 45 ken
_h=np.array([-.793,-.609]);_h/=np.hypot(*_h);_r=np.array([_h[1],-_h[0]])
_K=4096/(678.5743792372161+633.336087289097);O=np.array([55/_K,-60/_K])-_r*1.33
U=_h+.023*_r;V=_r-.05*_h;U/=np.hypot(*U);V/=np.hypot(*V)
def W(a,b):p=O+U*a+V*b;return float(p[0]),float(p[1])
_I=np.linalg.inv(np.stack([U,V],1))
def L(x,y):return _I@(np.array([x,y])-O)
def save_mask(m,f):
    a=np.ascontiguousarray(np.repeat((m.astype(np.uint8)*255)[...,None],3,2));o=oiio.ImageOutput.create(f);o.open(f,oiio.ImageSpec(a.shape[1],a.shape[0],3,'uint8'));o.write_image(a);o.close()
def tube(face,m,pts,rs,col,n=7):
    R=[]
    for (x,y,z),r in zip(pts,rs):R.append([(x+r*math.cos(i*2*math.pi/n),y+r*math.sin(i*2*math.pi/n),z) for i in range(n)])
    for A,B in zip(R,R[1:]):
        for i in range(n):j=(i+1)%n;face(m,[A[i],A[j],B[j],B[i]],[(A[i][2]/1.6,i/n),(A[i][2]/1.6,(i+1)/n),(B[i][2]/1.6,(i+1)/n),(B[i][2]/1.6,i/n)],col)
def willow(face,x,y,g,h,rng):
    top=(x+.25,y-.1,g+h*.52);tube(face,'timber',[(x,y,g-.3),(x+.18,y+.05,g+h*.18),(x+.05,y-.05,g+h*.36),top],[.34,.27,.24,.20],(.48,.42,.36),9)
    for b in range(9):
        t=b*2.4+rng.uniform(-.3,.3);R=rng.uniform(1.0,2.5);z=h*rng.uniform(.78,1.0);dx,dy=math.cos(t),math.sin(t);tip=(top[0]+dx*R,top[1]+dy*R,g+z);mid=(top[0]+dx*R*.4,top[1]+dy*R*.4,g+h*.76);tube(face,'timber',[top,mid,tip],[.13,.08,.03],(.46,.40,.34),6)
        for i in range(230):
            f=rng.uniform(.25,1.12);bx,by=top[0]+dx*R*f+rng.normal(0,.34),top[1]+dy*R*f+rng.normal(0,.34);zt=g+h*.76+(z-h*.76)*min(f,1)+rng.uniform(-.1,.35);ln=rng.uniform(.35,.80)*h*(.55+.4*f);ln=min(ln,zt-g-.8);k=rng.uniform(.65,1.25);c=(.52*k,.66*k,.20*k);an=rng.uniform(0,math.pi);wd=rng.uniform(.045,.085);wx,wy=math.cos(an)*wd,math.sin(an)*wd;P=[(bx+dx*.5*math.sin(q*1.4),by+dy*.5*math.sin(q*1.4),zt-ln*q**1.3,1-.55*q) for q in(0,.35,.7,1)]
            for p,q in zip(P,P[1:]):face('willow',[(p[0]-wx*p[3],p[1]-wy*p[3],p[2]),(p[0]+wx*p[3],p[1]+wy*p[3],p[2]),(q[0]+wx*q[3],q[1]+wy*q[3],q[2]),(q[0]-wx*q[3],q[1]-wy*q[3],q[2])],[(p[2],0),(p[2],.1),(q[2],.1),(q[2],0)],c)
def torii(face,x,y,g,ax,w,col,m='lacquer'):
    h=w*1.05;q=lambda s,z:(x+ax[0]*s,y+ax[1]*s,z)
    for s in(-w/2,w/2):tube(face,m,[q(s*1.06,g-.2),q(s,g+h)],[.15,.13],col,10)
    n=(ax[1],-ax[0])
    for s0,z,hh,d in((w*.5+.35,h*.76,.18,.07),(w*.5+.65,h,.20,.10),(w*.5+.8,h+.2,.14,.16)):
        A=[(x+ax[0]*s+n[0]*o,y+ax[1]*s+n[1]*o) for s,o in((-s0,-d),(s0,-d),(s0,d),(-s0,d))]
        for i in range(4):a,b=A[i],A[(i+1)%4];face(m,[(*a,g+z),(*b,g+z),(*b,g+z+hh),(*a,g+z+hh)],[(0,0),(1,0),(1,.1),(0,.1)],col)
        for zz in(g+z,g+z+hh):face(m,[(*a,zz) for a in A],[(0,0),(1,0),(1,.1),(0,.1)],col)
