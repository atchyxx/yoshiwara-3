"""Joint motion of a figure; the same formulas run in the viewer's vertex shader (web/main.js, RIG). Blender axes: +y is forward.
rig x: signed arm weight (right +, left -; up to 1 = upper arm, 1..2 = forearm). rig y: 1 head, 2 right leg, 4 left leg, 6 carried thing, 0 body."""
import numpy as np
def swing(u):u%=1.;return 0. if u<.6 else np.sin(np.pi*(u-.6)/.4)**2
def hachi(p,ph):                                         # soto-hachimonji: the free foot goes round the outside before it is set down in front
    a,b=swing(ph),swing(ph+.5);p=dict(p,side=(.185*a,-.185*b),yaw=(-.10-.42*a,.10+.42*b),sway=.030*np.sin(2*np.pi*(ph-.05)),twist=p['twist']*.64);p['fR']=(p['fR'][0],p['fR'][1]*.55);p['fL']=(p['fL'][0],p['fL'][1]*.55);return p
def foot(u,a):                                           # one foot over a stride: planted for 60 %, then swung through
    u%=1.
    if u<.6:return a*(1-2*u/.6),0.
    t=(u-.6)/.4;return a*(-1+2*t*t*(3-2*t)),.055*np.sin(np.pi*t)
def walk(ph,stride,down,fem):
    a=.3*stride;R,L=foot(ph,a),foot(ph+.5,a);k=.22 if fem else .29;s=R[0]/a
    return dict(fR=R,fL=L,arm=(-k*s*down[0],k*s*down[1]),elb=((.16+.14*max(-s,0))*down[0],(.16+.14*max(s,0))*down[1]),twist=.07*s,sway=.012*np.sin(2*np.pi*(ph-.05)),bob=-.016+.016*np.cos(4*np.pi*(ph-.55)))
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def bend(v,r,p,sc,dz=0.):
    v=np.array(v,float);x,z=r[:,0],r[:,1]
    def rx(w,oy,oz,a):A=a*w;c,s=np.cos(A),np.sin(A);y,h=v[:,1]-oy,v[:,2]-oz;v[:,1]=oy+y*c-h*s;v[:,2]=oz+y*s+h*c
    leg=np.where(np.abs(z-2)<.5,1,np.where(np.abs(z-4)<.5,2,0));q=np.clip((.88*sc-v[:,2])/(.83*sc),0,1.05)
    for i,f in((1,p['fR']),(2,p['fL'])):m=leg==i;v[m,1]+=(f[0]*q+1.6*f[1]*np.sin(np.pi*np.clip(q,0,1)))[m];v[m,2]+=(f[1]*q)[m]
    if 'side' in p:
        for i,f,d,y,s in((1,p['fR'],p['side'][0],p['yaw'][0],1),(2,p['fL'],p['side'][1],p['yaw'][1],-1)):m=leg==i;A=(y*q)[m];c,s_=np.cos(A),np.sin(A);cx,cy=s*.072*sc,(f[0]*q+.02)[m];X,Y=v[m,0]-cx,v[m,1]-cy;v[m,0]=cx+X*c-Y*s_+d*q[m];v[m,1]=cy+X*s_+Y*c
        m=(np.abs(z)<.5)&(np.abs(x)<.01)&(v[:,2]<.86*sc);w=np.clip(v[:,0]*6.5,-1,1)*.5+.5;v[m,0]+=((p['side'][1]*(1-w)+p['side'][0]*w)*.45*np.clip((.70*sc-v[:,2])/(.70*sc),0,1))[m]
    if dz>-.1:m=(np.abs(z)<.5)&(np.abs(x)<.01)&(v[:,2]<.86*sc);w=np.clip(v[:,0]*6.5,-1,1)*.5+.5;h=(p['fL'][0]*(1-w)+p['fR'][0]*w)*.86*np.clip((.86*sc-v[:,2])/(.80*sc),0,1)**1.15;v[m,1]+=h[m]
    for sg,i in((1,0),(-1,1)):w=np.clip(sg*x,0,2);rx(np.clip(w-1,0,1),-.018*sc,1.040*sc+dz,p['elb'][i]);rx(np.clip(w,0,1),-.012*sc,1.252*sc+dz,p['arm'][i])
    w=ss(.90*sc+dz,1.22*sc+dz,v[:,2])*p['twist'];c,s=np.cos(w),np.sin(w);X,Y=v[:,0].copy(),v[:,1].copy();v[:,0]=X*c-Y*s;v[:,1]=X*s+Y*c
    v[:,0]+=p['sway']*np.clip(v[:,2]/.9,0,1);v[:,2]+=p['bob']*np.clip(v[:,2]/.9,0,1)*(leg==0);return v
