"""Procedural facade/roof textures + ground texture from GSI photo and PLATEAU roads."""
import sys,os,json
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from conf import *
import numpy as np, OpenImageIO as oiio
D=H+'/../data';T=H+'/../web/assets/tex';os.makedirs(T,exist_ok=True)
rng=np.random.default_rng(7)
def rd(p):
    i=oiio.ImageInput.open(p);a=i.read_image('uint8');i.close();return a[...,:3].astype(np.float32)/255
def wr(n,a,q=90,d=T):
    a=(np.clip(a,0,1)*255+.5).astype(np.uint8)
    if a.ndim==2:a=np.repeat(a[...,None],3,2)
    a=np.ascontiguousarray(a);o=oiio.ImageOutput.create(f'{d}/{n}');s=oiio.ImageSpec(a.shape[1],a.shape[0],3,'uint8');s.attribute('CompressionQuality',q);o.open(f'{d}/{n}',s);o.write_image(a);o.close()
def blur(a,r,n=3,wrap=False):
    for _ in range(n):
        for ax in(0,1):
            pw=[(0,0)]*a.ndim;pw[ax]=(r+1,r);c=np.cumsum(np.pad(a,pw,mode='wrap' if wrap else 'edge'),axis=ax,dtype=np.float64);k=2*r+1;L=a.shape[ax]
            a=((np.take(c,np.arange(k,k+L),ax)-np.take(c,np.arange(0,L),ax))/k).astype(np.float32)
    return a
def noise(n,r): 
    a=blur(rng.random((n,n)).astype(np.float32),r,2,True);return (a-a.mean())/(a.std()+1e-6)
N=512
class Tex:
    def __init__(s,base):
        s.c=np.ones((N,N,3),np.float32)*np.array(base,np.float32);s.h=np.zeros((N,N),np.float32);s.r=np.full((N,N),.85,np.float32);s.e=np.zeros((N,N,3),np.float32)
    def box(s,x0,y0,x1,y1,c=None,h=None,r=None,e=None):   # units 0..1, y from the bottom
        k=np.s_[int(round((1-y1)*N)):int(round((1-y0)*N)),int(round(x0*N)):int(round(x1*N))]
        if c is not None:s.c[k]=c
        if h is not None:s.h[k]=h
        if r is not None:s.r[k]=r
        if e is not None:s.e[k]=e
    def window(s,x0,y0,x1,y1,lit=None,frame=(.55,.56,.57),mull=1):
        f=.008;s.box(x0-f,y0-f,x1+f,y1+f,frame,.6,.5)
        g=rng.uniform(.06,.16);s.box(x0,y0,x1,y1,(g*.8,g*.95,g*1.05),-.8,.12)
        if rng.random()<.45:   # curtain
            w=(x1-x0)*rng.uniform(.3,.5);cc=rng.uniform(.45,.7);s.box(x0,y0,x0+w,y1,(cc,cc*.97,cc*.9),-.7,.4)
        if lit is not None:s.box(x0,y0,x1,y1,e=lit)
        for i in range(1,mull+1):
            m=x0+(x1-x0)*i/(mull+1);s.box(m-f/2,y0,m+f/2,y1,frame,.3,.5,(0,0,0))
    def save(s,n,grime=.05,str_=2.5):
        g=1+grime*noise(N,6)+grime*.7*noise(N,1);streak=np.repeat(blur(rng.random((1,N)).astype(np.float32),2,1,True),N,0);g=g*(1+.25*(streak-.5))
        wr(n+'_c.jpg',s.c*g[...,None]);wr(n+'_e.jpg',s.e)
        h=s.h+.12*noise(N,1)*(s.r>.3);dx=(np.roll(h,-1,1)-np.roll(h,1,1))*str_/2;dy=(np.roll(h,1,0)-np.roll(h,-1,0))*str_/2
        n_=np.stack([-dx,-dy,np.ones_like(h)],-1);n_/=np.linalg.norm(n_,axis=-1,keepdims=True);wr(n+'_n.jpg',n_*.5+.5,93)
        wr(n+'_r.jpg',np.stack([np.ones_like(s.r),np.clip(s.r+.05*noise(N,3),.05,1),np.zeros_like(s.r)],-1))
def lit(p=1):
    if rng.random()>p:return (0,0,0)
    k=rng.uniform(.45,1);return tuple(k*np.array([(1,.72,.38),(1,.82,.55),(.85,.93,1)][rng.choice(3,p=[.5,.33,.17])]))
# --- upper floors: tile = 4 bays x 2 floors
t=Tex((.80,.79,.76))
for y in np.arange(0,1,1/32):t.box(0,y,1,y+.004,(.66,.65,.62),-.35)
for f in(0,.5):
    for b in range(4):
        q=rng.random()
        if q<.7:t.window(b/4+.05,f+.15,b/4+.20,f+.36,lit())
        elif q<.85:t.window(b/4+.09,f+.26,b/4+.16,f+.36,lit())
        if rng.random()<.35:t.box(b/4+.06,f+.03,b/4+.14,f+.11,(.78,.78,.75),1,.6)
t.save('res')
t=Tex((.74,.69,.60));wood=(.17,.095,.055)      # ryo-tei style upper floor: plaster, timber, lattice
for f in(0,.5):
    t.box(0,f,1,f+.045,wood,.8,.6);t.box(0,f+.42,1,f+.46,wood,.8,.6)
    for b in range(4):
        t.box(b/4-.0,f,b/4+.018,f+.5,wood,.8,.6);t.box(b/4+.03,f+.10,b/4+.24,f+.38,(.62,.56,.44),-.3,.7,tuple(np.array([1,.62,.27])*rng.choice([0,.45,.8])))
        for x in np.linspace(b/4+.03,b/4+.24,9):t.box(x,f+.10,x+.007,f+.38,wood,.4,.6,(0,0,0))
        t.box(b/4+.03,f+.24,b/4+.245,f+.25,wood,.4,.6,(0,0,0));t.box(b/4+.02,f+.09,b/4+.25,f+.105,wood,1,.6)
t.save('ryo')
t=Tex((.78,.75,.71))                            # apartment: balconies
for f in(0,.5):
    t.box(0,f+.17,1,f+.46,(.36,.35,.34),-1.5)
    for b in range(4):t.window(b/4+.045,f+.17,b/4+.205,f+.41,lit(1),mull=1)
    t.box(0,f,1,f+.17,(.80,.78,.74),1.2)
    t.box(0,f+.165,1,f+.18,(.6,.6,.6),1.5,.4)
    for b in range(0,4,2):t.box(b/4-.0,f,b/4+.014,f+.5,(.72,.70,.67),1.5)
t.save('apt')
t=Tex((.72,.72,.71))                            # office
for f in(0,.5):
    for b in range(8):t.window(b/8+.012,f+.14,b/8+.113,f+.40,lit(1),mull=0)
for y in(0,.5):t.box(0,y,1,y+.008,(.5,.5,.5),-.5)
t.save('off')
t=Tex((.30,.40,.44));t.r[:]=.12                 # curtain wall
for f in np.arange(0,1,.25):
    for b in range(8):
        g=rng.uniform(.75,1.15);t.box(b/8,f,b/8+.125,f+.25,(.24*g,.33*g,.37*g),0,.1,lit(1));t.box(b/8,f,b/8+.006,f+.25,(.55,.58,.6),.6,.35,(0,0,0))
    t.box(0,f,1,f+.035,(.34,.40,.42),.4,.3,(0,0,0))
t.save('glass',.02)
# --- ground floors: 4 bays x 1 floor
t=Tex((.76,.75,.72));t.box(0,0,1,.06,(.45,.45,.44),.4)
t.window(.05,.36,.20,.76,lit());t.box(.30,.04,.43,.74,(.25,.16,.10),-.6,.5);t.box(.32,.45,.41,.70,(.4,.38,.3),-.8,.2,(.6,.42,.2))
t.box(.52,.03,.93,.76,(.60,.61,.60),-.5,.45)
for y in np.arange(.03,.76,.03):t.box(.52,y,.93,y+.007,(.42,.43,.43),-.9,.45)
t.save('gres')
t=Tex((.58,.57,.55));t.box(0,.80,1,.98,(.70,.68,.62),.9,.5,(.55,.5,.4))
for b in range(4):
    if b in(1,):
        t.box(b/4+.01,.02,b/4+.24,.78,(.58,.60,.60),-.5,.45)
        for y in np.arange(.02,.78,.026):t.box(b/4+.01,y,b/4+.24,y+.006,(.42,.43,.44),-.9,.45)
    else:t.window(b/4+.015,.04,b/4+.235,.78,(.95,.86,.68))
t.save('gshop')
t=Tex((.20,.115,.065))                          # traditional frontage: lit entrance hall between lattices
t.box(0,.0,1,.05,(.40,.39,.37),.5)
for b in(0,2,3):
    t.box(b/4+.01,.05,b/4+.24,.82,(.40,.30,.18),-.6,.7,(.42,.22,.08))
    for x in np.arange(b/4+.01,b/4+.24,.0155):t.box(x,.05,x+.0075,.82,(.21,.115,.06),.5,.6,(0,0,0))
    for y in(.30,.56):t.box(b/4+.01,y,b/4+.24,y+.014,(.21,.115,.06),.7,.6,(0,0,0))
t.box(.262,.05,.488,.80,(.78,.60,.40),-1.5,.6,(1,.70,.36));t.box(.262,.05,.488,.17,(.42,.26,.14),-1.2,.4,(.55,.30,.13));t.box(.33,.22,.42,.66,(.85,.74,.55),-1.5,.7,(1,.80,.52))
t.box(0,.83,1,1,(.17,.095,.055),.9,.6)
for b in range(4):t.box(b/4-.0,0,b/4+.016,1,(.16,.09,.05),1.2,.6)
t.save('gryo')
# --- roof tiles (kawara): 8x8 tiles
yy,xx=np.mgrid[0:N,0:N]/N;px=(xx*12)%1;py=((1-yy)*10)%1
t=Tex((.78,.78,.78));t.h=(1.2*np.cos((px-.3)*2*np.pi)+1.6*(1-py));t.h*=1.3
idx=(np.floor(xx*12)+13*np.floor((1-yy)*10)).astype(int);v=rng.uniform(.80,1.12,400)[idx]
t.c=np.repeat((.80*v*(.62+.38*np.clip((1-py)*5,0,1))*(.86+.14*np.cos((px-.3)*2*np.pi)))[...,None],3,2).astype(np.float32);t.r[:]=.52;t.save('kawara',.05,1.6)
t=Tex((.8,.8,.8));                              # sheet-metal roof
for x in np.arange(0,1,1/10):t.box(x,0,x+.014,1,(.86,.86,.86),2)
t.r[:]=.45;t.save('metal',.05)
t=Tex((.62,.62,.61));t.save('conc',.07)
t=Tex((.8,.8,.8));t.c*=(1+.22*noise(N,2)+.2*noise(N,5))[...,None];t.h=noise(N,2)*1.2+noise(N,5);t.save('leaf',.12)
t=Tex((.17,.17,.175))                           # expressway deck, u across, v along (12 m)
for x in(.045,.945):t.box(x,0,x+.009,1,(.75,.75,.73))
t.box(.488,0,.512,1,(.55,.55,.53),1.5)
for x in(.255,.745):t.box(x,0,x+.008,.5,(.75,.75,.73))
t.save('deck',.07)
# --- ground
ph=rd(D+'/ortho.png');Hh,W=ph.shape[:2];X0,Y0=xy(LAT0,LON0);X1,Y1=xy(LAT1,LON1);S=json.load(open(D+'/scene.json'));k=W/(X1-X0)
def fill(mask,ring,val=1):
    p=np.array([((q[0]-X0)*k,(Y1-q[1])*k) for q in ring]);a=max(int(p[:,1].min()),0);b=min(int(p[:,1].max())+1,Hh)
    q=np.roll(p,-1,0)
    for y in range(a,b):
        yc=y+.5;m=(p[:,1]<=yc)!=(q[:,1]<=yc);xs=np.sort(p[m,0]+(yc-p[m,1])/(q[m,1]-p[m,1])*(q[m,0]-p[m,0]))
        for i in range(0,len(xs)-1,2):mask[y,max(int(xs[i]+.5),0):max(int(xs[i+1]+.5),0)]=val
road=np.zeros((Hh,W),np.float32);bm=np.zeros((Hh,W),np.float32)
for r in S['road']:
    fill(road,r['rings'][0]); [fill(road,x,0) for x in r['rings'][1:]]
for b in S['bldg']:fill(bm,b['rings'][0]); 
np.save(D+'/road.npy',road>0);np.save(D+'/bmask.npy',bm>0)
lum=ph.mean(-1,keepdims=True);n=np.tile(blur(rng.random((1024,1024)).astype(np.float32),1,1,True),(4,4))[:Hh,:W,None]-.5
asp=np.array([.30,.297,.293],np.float32)*(1+.5*n)
rm=blur(road,1,1)[...,None]
keep=np.clip((lum-.30)/.25,0,1)*np.clip(1-(ph.max(-1,keepdims=True)-ph.min(-1,keepdims=True))*4,0,1)*.80+.05
g_road=asp*(1-keep)+ph*keep
dark=np.clip((.24-lum)/.16,0,1);green=np.clip((ph[...,1:2]-np.maximum(ph[...,:1],ph[...,2:3]))*18,0,1)
g_oth=ph*1.12*(1-dark*.6*(1-green))+np.array([.34,.33,.31],np.float32)*(1+.4*n)*dark*.6*(1-green)
g=g_road*rm+g_oth*(1-rm);g*=1-.42*blur(bm,5,2)[...,None]
wr('ground.jpg',g,88);wr('ortho.jpg',np.clip(ph*1.18,0,1),86)
