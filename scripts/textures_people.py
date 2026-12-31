"""Painted faces (atlas 4 x 2), hair strands and woven kimono cloth. All invented faces."""
import os,numpy as np,OpenImageIO as oiio
T=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../web/assets/tex')+'/';R=np.random.default_rng(5)
def wr(n,a,q=92):
    a=np.clip(a,0,1);a=np.repeat(a[...,None],3,2) if a.ndim==2 else a;a=np.ascontiguousarray((a*255+.5).astype(np.uint8));o=oiio.ImageOutput.create(T+n);s=oiio.ImageSpec(a.shape[1],a.shape[0],3,'uint8');s.attribute('CompressionQuality',q);o.open(T+n,s);o.write_image(a);o.close()
def noise(N,c):
    g=R.normal(size=(c,c));x=np.arange(N)*c/N;i=x.astype(int);f=x-i;f=f*f*(3-2*f);j=(i+1)%c;h=g[:,i]*(1-f)+g[:,j]*f;return h[i]*(1-f)[:,None]+h[j]*f[:,None]
def nrm(h,k):dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;n=np.stack([-dx,dy,np.ones_like(h)],2);return n/np.linalg.norm(n,axis=2,keepdims=True)*.5+.5
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
N=512;X,Z=np.meshgrid((np.arange(N)+.5)/N*.17-.085,.10-(np.arange(N)+.5)/N*.225)
def g(x,z,sx,sz):return np.exp(-((X-x)/sx)**2-((Z-z)/sz)**2)
def cell(kind,sk,old=0,brow=1.):
    a=np.ones((N,N,3))*np.array(sk);a*=(1+.018*noise(N,90)+.014*noise(N,24)+.012*noise(N,200))[...,None];lay=lambda m,c:a.__setitem__(slice(None),a*(1-m[...,None])+np.array(c)*m[...,None]);AX=np.abs(X)
    pw=kind=='powder';red=np.array(sk)*((1.0,.80,.76) if not pw else (1.0,.86,.86))
    lay((.24 if kind=='man' else .30)*(g(.040,-.028,.022,.018)+g(-.040,-.028,.022,.018)),red);lay(.22*g(0,-.032,.012,.012),red)
    sh=np.array(sk)*(.70,.58,.54)
    lay(.38*(np.exp(-((AX-.031)/.021)**2-((Z-.004)/.011)**2)),sh);lay(.30*np.exp(-((AX-.014)/.004)**2-((Z-.004)/.016)**2),sh);lay(.42*g(0,-.047,.012,.0035),sh);lay(.30*g(0,-.081,.015,.004),sh)
    for s in(-1,1):lay(.85*g(s*.0062,-.0425,.0032,.0017),np.array(sk)*(.28,.17,.15))
    # eyes: narrow almond, single lid
    ex=(AX-.0312)/.0145;u=np.clip(1-ex**2,0,1);up=.0042*u**.62+.0010*ex-.0002;lo=-.0030*u**.8+.0008*ex;ins=ss(-.0004,.0004,up-Z)*ss(-.0004,.0004,Z-lo)*(np.abs(ex)<1);d=np.hypot(AX-.0312,Z-.0004)
    lay(ins,(.80,.77,.73));lay(ins*ss(.0060,.0052,d),(.085,.050,.032));lay(ins*ss(.0028,.0022,d),(.01,.01,.01));lay(ins*ss(.0060,.0050,d)*ss(.0044,.0054,d),(.03,.02,.015));lay(ins*.45*ss(.0022,.0,up-Z),(.05,.03,.03));lay(np.exp(-(np.hypot(AX-.0312-.0016*np.sign(X),Z-.0022)/.0008)**2)*ins,(1,1,1))
    ln=(np.abs(ex)<1.06);lay(ln*np.exp(-((Z-up-.0003)/.0009)**2)*.95,(.04,.025,.022));lay(ln*np.exp(-((Z-lo)/.0006)**2)*.38*ss(-.6,.9,ex),(.12,.07,.06));lay(.35*(np.abs(ex)<1.1)*np.exp(-((Z-up-.0040)/.0009)**2),sh)
    # brows, drawn as fine strokes
    bz=.0195+.0035*np.clip(1-((AX-.034)/.02)**2,-1,1)+(.0015 if kind!='man' else 0);w=(.0036 if kind=='man' else .0024)*brow*ss(.0545,.036,AX)*ss(.012,.018,AX)+1e-5;st=.72+.28*np.sin(X*5200+Z*2600*np.sign(X)+2*noise(N,60));lay(np.exp(-((Z-bz)/w)**2)*st*.88*(w>3e-4),(.05,.038,.034))
    # mouth
    mx=np.clip(1-(X/.0225)**2,0,1);cup=.0049*mx**.7*(1-.22*np.exp(-(X/.0035)**2));clo=.0062*mx**.75;lip=(.62,.33,.29) if kind=='man' else (.66,.13,.13) if pw else (.70,.27,.25);k=.72 if kind!='man' else .55
    if pw:mx=np.clip(1-(X/.0165)**2,0,1);cup*=mx**.5;clo*=mx**.5
    m=ss(-.0006,.0006,Z+.0645+clo)*ss(-.0006,.0006,-.0645+cup-Z)*(mx>0);lay(m*k,np.array(lip)*1.0);lay(np.exp(-((Z+.0645-.0006*np.cos(X*260)-(.0011*(X/.0225)**2 if kind!='man' else 0))/.0007)**2)*(np.abs(X)<.0235)*.85,(.20,.07,.06));lay(m*.25*g(0,-.0685,.008,.0014),(1,.85,.82))
    if kind=='man':
        lay(.20*ss(-.046,-.060,Z)*ss(.078,.050,AX)*(1-m)*(.8+.2*noise(N,150)),(.30,.29,.29));sc=ss(.052,.064,Z-.10*AX**1.0*0+.0*AX);lay(.34*sc*(.9+.1*noise(N,220)),(.42,.44,.45))
        for s in(-1,1):lay(.30*(old+.25)*np.exp(-((s*X-(.018+(-.040-Z)*.50))/.0016)**2)*ss(-.036,-.044,Z)*ss(-.068,-.058,Z),sh*.8)
        if old:
            for z in(.036,.043,.050):lay(.24*np.exp(-((Z-z-.002*np.cos(X*70))/.0010)**2)*ss(.045,.02,AX),sh*.8)
            for s in(-1,1):lay(.30*np.exp(-((Z+.0085+.10*(s*X-.031)**2/.02)/.0011)**2)*ss(.016,.008,np.abs(s*X-.031)),sh*.85)
    e=ss(.079,.074,AX)*ss(-.112,-.104,Z)*ss(.099,.094,Z);return a*e[...,None]+np.array(sk)*(1-e[...,None])
tan=[(.80,.61,.48),(.74,.54,.41),(.84,.67,.54),(.70,.51,.39)]
A=[cell('man',tan[0]),cell('man',tan[1],1,1.2),cell('man',tan[2],0,.85),cell('man',tan[3],.6,1.1),cell('woman',(.86,.70,.58)),cell('woman',(.83,.66,.53),0,1.1),cell('powder',(.90,.82,.75)),cell('powder',(.89,.80,.72),0,.8)]
wr('face.jpg',np.concatenate([np.concatenate(A[:4],1),np.concatenate(A[4:],1)],0),94)
M=1024;st=noise(M,512)*.4;x=np.arange(M);lines=sum(np.sin(2*np.pi*x*f/M+p)*a for f,p,a in zip(R.integers(40,400,40),R.uniform(0,6,40),R.uniform(.1,.3,40)));h=(lines[None,:]+.6*noise(M,16)+.35*st);h=(h-h.min())/np.ptp(h);wr('hair_c.jpg',(.05+.10*h)[...,None]*np.array([1,.93,.90]));wr('hair_n.jpg',nrm(h,3.0));wr('hair_r.jpg',.34+.22*h)
K=512;u,v=np.meshgrid(np.arange(K)/K,np.arange(K)/K);wv=.5+.25*np.sin(u*2*np.pi*128)*np.sin(v*2*np.pi*128)+.10*noise(K,128);tri=lambda t:np.abs((t%1)*2-1)
def hexa():                                              # hemp-leaf star
    q=np.zeros((K,K));p=u*4,v*4
    for a in(0,60,120):
        c,s=np.cos(np.radians(a)),np.sin(np.radians(a));w=p[0]*c+p[1]*s*1.0;q=np.maximum(q,ss(.94,.99,tri(w)))
    return q
dots=lambda n,r:ss(r,r*.7,np.minimum(np.hypot((u*n)%1-.5,(v*n)%1-.5),1))
P=dict(kimA=1-.012*noise(K,8),kimB=1-.42*ss(.45,.5,tri(u*12)),kimC=1-.55*np.maximum(ss(.80,.86,tri(u*10)),ss(.80,.86,tri(v*10))),kimD=.62+.60*dots(16,.24),kimE=.66+.62*ss(.90,.96,np.maximum(tri(u*4+v*4),tri(u*4-v*4)))+.45*dots(4,.16),kimF=.70+.50*np.clip(sum(np.exp(-((((u-cx+.5)%1-.5)**2+((v-cy+.5)%1-.5)**2)/(r*(1+.22*np.cos(5*np.arctan2((v-cy+.5)%1-.5,(u-cx+.5)%1-.5))))**2)**3) for cx,cy,r in((.25,.3,.12),(.72,.62,.14),(.55,.12,.07),(.12,.75,.08),(.88,.2,.06))),0,1))
for n,p in P.items():wr(n+'_c.jpg',np.clip(p*.80*(.93+.14*wv),0,1)[...,None]*np.ones(3));wr(n+'_n.jpg',nrm(wv,.55));wr(n+'_r.jpg',.78+.12*wv)
print('ok')
