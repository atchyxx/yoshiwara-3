import sys,os,json,glob
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from conf import *
import numpy as np, OpenImageIO as oiio
D=H+'/../data'
def rd(p):
    i=oiio.ImageInput.open(p);a=i.read_image('uint8');i.close();return a[...,:3]
def mosaic(d,z,ext):
    x0,y0=map(int,tile(LAT1,LON0,z));x1,y1=map(int,tile(LAT0,LON1,z))
    return np.concatenate([np.concatenate([rd(f'{D}/{d}/{z}_{x}_{y}.{ext}') for x in range(x0,x1+1)],1) for y in range(y0,y1+1)],0),x0,y0
X0,Y0=xy(LAT0,LON0);X1,Y1=xy(LAT1,LON1)
def samp(img,x0,y0,z,W,Hh):
    lon=np.linspace(LON0,LON1,W);lat=np.linspace(LAT1,LAT0,Hh)
    u=np.array([tile(LAT0,l,z)[0] for l in lon]);v=np.array([tile(l,LON0,z)[1] for l in lat])
    u=(u-x0)*256-.5;v=(v-y0)*256-.5
    iu=np.clip(u.astype(int),0,img.shape[1]-2);iv=np.clip(v.astype(int),0,img.shape[0]-2)
    fu=np.clip(u-iu,0,1)[None,:];fv=np.clip(v-iv,0,1)[:,None]
    if img.ndim==3: fu=fu[...,None];fv=fv[...,None]
    g=lambda a,b:img[a][:,b].astype(np.float32)
    return g(iv,iu)*(1-fu)*(1-fv)+g(iv,iu+1)*fu*(1-fv)+g(iv+1,iu)*(1-fu)*fv+g(iv+1,iu+1)*fu*fv
def wr(p,a):
    o=oiio.ImageOutput.create(p);s=oiio.ImageSpec(a.shape[1],a.shape[0],a.shape[2],'uint8');s.attribute('CompressionQuality',92);o.open(p,s);o.write_image(a);o.close()
im,x0,y0=mosaic('photo',18,'jpg')
W=4096;HH=round(W*(Y1-Y0)/(X1-X0))
ph=np.clip(samp(im,x0,y0,18,W,HH),0,255).astype(np.uint8);wr(D+'/ortho.png',ph.copy())
d,x0,y0=mosaic('dem',15,'png');d=d.astype(np.int64)
v=d[...,0]*65536+d[...,1]*256+d[...,2];h=np.where(v<2**23,v,v-2**24)*.01;h[v==2**23]=np.nan
print('nan',np.isnan(h).sum(),'of',h.size)
while np.isnan(h).any():
    p=np.pad(h,1,constant_values=np.nan);n=np.stack([p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]]);m=np.isnan(h)
    c=(~np.isnan(n)).sum(0);s=np.nansum(n,0);f=m&(c>0);h[f]=s[f]/c[f]
g=samp(h,x0,y0,15,401,round(400*(Y1-Y0)/(X1-X0))+1);np.save(D+'/dem.npy',g)
print('extent',X0,Y0,X1,Y1,'dem',g.shape,g.min(),g.max(),'ortho',ph.shape)
B={}
for f in sorted(glob.glob(D+'/parsed/*_bldg.json')):
    for b in json.load(open(f)): B[b['id']+str(b['rings'][0][0])]=b
R=[r for f in sorted(glob.glob(D+'/parsed/*_tran.json')) for r in json.load(open(f))]
json.dump(dict(bldg=list(B.values()),road=R),open(D+'/scene.json','w'),ensure_ascii=False)
# overlay: outlines on photo, crop 440m around origin
def line(a,p,q,c):
    n=int(max(abs(p[0]-q[0]),abs(p[1]-q[1])))+1
    xs=np.linspace(p[0],q[0],n).astype(int);ys=np.linspace(p[1],q[1],n).astype(int);k=(xs>=0)&(xs<a.shape[1])&(ys>=0)&(ys<a.shape[0]);a[ys[k],xs[k]]=c
px=lambda p:((p[0]-X0)/(X1-X0)*W,(Y1-p[1])/(Y1-Y0)*HH)
o=ph.copy()
for b in B.values():
    c=(255,40,160) if (b['cho'] or '').startswith('千束４') else (255,230,0)
    for r in b['rings']:
        for i in range(len(r)): line(o,px(r[i]),px(r[(i+1)%len(r)]),c)
cx,cy=map(int,px((0,0)));q=720
wr(D+'/chk_overlay.png',o[cy-q:cy+q,cx-q:cx+q].copy());wr(D+'/chk_photo.png',ph[::3,::3].copy())
