"""Close-range textures for the alley: timber, asphalt, washi, and the mask of lanes in front of the frontages."""
import sys,os,json,math
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from conf import *
import numpy as np,OpenImageIO as oiio
D=H+'/../data';T=H+'/../web/assets/tex';rng=np.random.default_rng(23);N=1024
def wr(n,a,q=90):
    a=(np.clip(a,0,1)*255+.5).astype(np.uint8);a=np.repeat(a[...,None],3,2) if a.ndim==2 else a;a=np.ascontiguousarray(a)
    o=oiio.ImageOutput.create(f'{T}/{n}');s=oiio.ImageSpec(a.shape[1],a.shape[0],3,'uint8');s.attribute('CompressionQuality',q);o.open(f'{T}/{n}',s);o.write_image(a);o.close()
fx=np.fft.fftfreq(N)[None,:]*N;fy=np.fft.fftfreq(N)[:,None]*N
def field(sx,sy):      # tileable gaussian noise with feature size sx,sy (px)
    f=np.fft.fft2(rng.normal(size=(N,N)))*np.exp(-2*((fx*sx/N)**2+(fy*sy/N)**2)*math.pi);a=np.real(np.fft.ifft2(f));return ((a-a.mean())/a.std()).astype(np.float32)
def nrm(h,k):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,1,0)-np.roll(h,-1,0))*k;n=np.stack([-dx,-dy,np.ones_like(h)],-1);return n/np.linalg.norm(n,axis=-1,keepdims=True)*.5+.5
orm=lambda r:np.stack([np.ones_like(r),np.clip(r,.04,1),np.zeros_like(r)],-1)
# timber: grain runs along u
g=field(180,2.2);f=field(60,1);w=field(220,26);ring=np.sin((w*2.2+np.arange(N)[:,None]/N*2*np.pi*9))
v=.60+.055*g+.03*f+.055*ring+.04*field(90,60);c=v[...,None]*np.array([1.0,.77,.57]);wr('timber_c.jpg',c);h=g*.6+f*.5+ring*.4;wr('timber_n.jpg',nrm(h,.35),92);wr('timber_r.jpg',orm(.60-.04*ring+.04*g))
# asphalt, 2.4 m tile: aggregate, worn wheel polish, hairline cracks, damp patches
a1,a2,a3=field(2.2,2.2),field(4.5,4.5),field(90,90);st=np.clip(a2-.7,0,2);cr=np.abs(field(46,46)+.25*field(9,9));crack=np.clip(1-cr/.022,0,1)*(field(150,150)>.55)
damp=1/(1+np.exp(-(field(120,120)+.2*a2-.95)*2.6))*.10      # almost dry: full damp patches read as puddles in daylight
alb=.235+.030*a1+.055*st+.018*a3;alb=alb*(1-.65*crack)*(1-.36*damp);c=alb[...,None]*np.array([1.0,.985,.96]);c+=(st*.05*np.clip(field(7,7),0,1))[...,None]*np.array([1,.9,.75])
wr('asph_c.jpg',c);h=(a1*.35+np.minimum(a2,1.2)*.8)*(1-.55*damp)-crack*2.5;wr('asph_n.jpg',nrm(h,.42),92);wr('asph_r.jpg',orm(.80+.05*a1-.46*damp))
# washi paper for shoji and lantern skin
p=.90+.030*field(5,5)+.02*field(40,2)+.02*field(2,40);wr('washi_c.jpg',p[...,None]*np.array([1,.965,.90]));wr('washi_n.jpg',nrm(field(5,5)*.4,.2));wr('washi_r.jpg',orm(.82+.03*field(9,9)))
# lane mask: every present-day road gets the close-range asphalt
m=np.load(D+'/road.npy')[::2,::2].astype(np.float32);p=np.pad(m,1,mode='edge');m=sum(p[1+i:p.shape[0]-1+i,1+j:p.shape[1]-1+j] for i in(-1,0,1) for j in(-1,0,1))/9;wr('lane.jpg',m,92)
# --- Edo: plank roof, thatch, earth
def save(n,c,h,r,k):wr(n+'_c.jpg',c);wr(n+'_n.jpg',nrm(h,k),92);wr(n+'_r.jpg',orm(r))
yy,xx=np.mgrid[0:N,0:N]/N;row=np.floor(yy*14).astype(int);fr=(yy*14)%1;w_=(xx*22+row*.37)%22;col=np.floor(w_).astype(int);tone=rng.uniform(.62,1.08,(14,22))[row%14,col%22];ed=np.minimum(w_%1,1-w_%1)
g=field(1.2,40);v=.62*tone*(1+.10*g)*np.clip(.55+fr*2.2,0,1)*np.clip(.6+ed*12,0,1);save('itabuki',v[...,None]*np.array([1,.93,.84]),(1-fr)*-3+.3*g,.86+.04*g,.5)
g=field(1.3,34);v=.52+.10*g+.05*field(50,50);save('thatch',v[...,None]*np.array([1,.86,.62]),g,.95+0*g,.6)
a1,a2,a3=field(2,2),field(9,9),field(110,110);v=.50+.035*a1+.03*a2+.03*a3;save('soil',v[...,None]*np.array([1,.86,.69]),a1*.5+a2*1.2,.93+.02*a1,.4)
fr=(yy*7)%1;row=np.floor(yy*7).astype(int);bt=np.minimum((xx*4)%1,1-(xx*4)%1)<.035;g=field(120,1.6);v=(.50+.05*g)*(.9+.2*rng.random(7)[row])*np.clip(.45+fr*3,0,1);v=np.where(bt,.46+.03*g,v);save('shitami',v[...,None]*np.array([1,.84,.70]),np.where(bt,3.,(1-fr)*2.2)+.3*g,.8+0*g,.6)
v=.93+.012*field(30,30)+.012*field(140,60);save('shikkui',v[...,None]*np.array([1,.985,.95]),field(12,12)*.3,.9+0*v,.15)
# blossom spray with alpha
n=512;rgb=np.ones((n,n,3),np.float32)*np.array([.97,.84,.88]);al=np.zeros((n,n),np.float32);yy,xx=np.mgrid[0:n,0:n].astype(np.float32)
for _ in range(105):
    t,q=rng.uniform(0,6.283),math.sqrt(rng.random())*205;cx,cy=256+q*math.cos(t),256+q*math.sin(t);R=rng.uniform(21,33);p0=rng.uniform(0,6.283);sq=rng.uniform(.55,1);dx,dy=(xx-cx),(yy-cy)/sq;r=np.hypot(dx,dy);a=np.arctan2(dy,dx)+p0;ed=R*(.62+.38*np.abs(np.cos(a*2.5))**.7);m=r<ed;k=rng.uniform(.86,1.0);c=np.stack([k*np.ones_like(r),k*(.80+.16*np.clip(r/R,0,1)),k*(.85+.12*np.clip(r/R,0,1))],-1);c[r<R*.16]=(.80,.50,.45);rgb[m]=c[m];al[m]=1
o=np.ascontiguousarray((np.dstack([rgb,al])*255).astype(np.uint8));w=oiio.ImageOutput.create(T+'/sakura.png');w.open(T+'/sakura.png',oiio.ImageSpec(n,n,4,'uint8'));w.write_image(o);w.close()
