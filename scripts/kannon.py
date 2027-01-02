"""Two standing Kannon in bronze and a lava-rock mound, carved as implicit solids. Usage: -- OUTDIR. Shapes follow photographs only loosely: a likeness of the pose, not a survey."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy
from figures import ell,cap,rbox,U,D,ss,nets,head_fn
HD=head_fn(dict(man=False,jaw=1.0,wide=1.0,nose=.0))
def torso(p,sway,K,folds):
    """robe: an oval whose centre and size change with height, with hanging and U-shaped folds"""
    x,y,z=p;K=np.array(K);f=lambda i:np.interp(z,K[:,0],K[:,i]);cx=sway*f(3);u=(x-cx);v=y-f(4);rx,ry=f(1),f(2);a=np.arctan2(u,v);low=1-ss(.55,1.02,z);amp=folds*low
    g=amp*(np.sin(a*9+1.1*np.sin(z*5))+.6*np.sin(a*15-2.2*z))*.5
    uf=.0042*np.sin(46*(z+2.6*u*u+.32*u)+1.5*np.sin(7*z))*ss(-.02,.10,v)*ss(.20,.55,z)*(1-ss(1.05,1.25,z))
    return np.maximum((np.sqrt((u/(rx+g))**2+(v/(ry+g))**2)-1)*np.minimum(rx,ry)*.9+uf,z-1.47)
def lotus(p,z0,r):
    x,y,z=p;a=np.arctan2(x,y);R=np.hypot(x,y);t=(z-z0)/.16;rr=r*(.72+.34*np.clip(t,0,1)**.7)*(1+.055*np.abs(np.cos(a*6)));return np.maximum((R-rr)*.7,np.maximum(z0-z,z-z0-.16))
KB=[(.0,.225,.19,-.5,.0),(.10,.190,.170,-.35,0),(.45,.172,.155,.35,.012),(.80,.190,.150,1,.0),(1.0,.150,.118,.75,0),(1.18,.165,.118,.35,-.005),(1.32,.175,.105,.1,-.012),(1.40,.095,.075,0,-.015),(1.46,.055,.055,0,-.015)]
def yoshiwara(p):
    """hands joined low at the breast round a jewel; a hood falls from the crown over the shoulders"""
    x,y,z=p;ax=np.abs(x);q=(ax,y,z);d=torso(p,.02,KB,.020)
    d=U(d,cap(q,(.165,-.01,1.30),(.215,.03,1.03),.062,.070),.05);d=U(d,cap(q,(.215,.03,1.03),(.055,.165,1.10),.066,.046),.04)
    for k in(0,1,2):d=U(d,cap(q,(.17-.03*k,.10+.02*k,1.00),(.20-.035*k,.075+.02*k,.60-.05*k),.030,.016),.03)          # sleeves hanging from the forearms
    d=U(d,cap(q,(.055,.165,1.10),(.012,.20,1.145),.026,.018),.02);d=U(d,ell(p,(0,.205,1.175),(.032,.032,.040)),.008)
    h=HD((x,y*1.0-.012,z-1.555));hood=ell(p,(0,-.030,1.600),(.108,.118,.140));hood=U(hood,cap(p,(0,-.050,1.60),(0,-.075,1.28),.105,.155),.07);hood=U(hood,ell(p,(0,-.025,1.735),(.050,.052,.055)),.03);hood=D(hood,np.maximum(np.maximum(ax-.066+.10*np.abs(z-1.55),-(y-.004)),np.abs(z-1.555)-.098),.012)
    d=U(d,hood,.012);d=np.minimum(d,U(h,ell(p,(0,.05,1.66),(.040,.014,.030)),.01))
    return U(d,lotus(p,-.15,.285),.012)
def tobita(p):
    """weight on one hip, one arm held out with the palm open, the other hand at the breast, scarves lifting at the sides"""
    x,y,z=p;ax=np.abs(x);q=(ax,y,z);sw=.075;d=torso(p,sw,KB,.022)
    d=U(d,cap(p,(-.160,-.01,1.31),(-.245,.04,1.12),.050,.046),.04);d=U(d,cap(p,(-.245,.04,1.12),(-.355,.20,1.045),.044,.027),.03);d=U(d,ell(p,(-.385,.245,1.040),(.024,.046,.014)),.014)
    d=U(d,cap(p,(.165,-.01,1.31),(.225,.02,1.07),.052,.050),.04);d=U(d,cap(p,(.225,.02,1.07),(.085,.155,1.165),.046,.028),.03);d=U(d,cap(p,(.085,.155,1.165),(.060,.180,1.235),.020,.012),.014)
    for s,a in((-1,((.215,.03,1.12),(.262,-.02,.92),(.240,-.04,.72),(.285,-.06,.54),(.390,-.07,.43),(.455,-.07,.47))),(1,((.215,.01,1.06),(.265,-.03,.86),(.230,-.05,.66),(.270,-.07,.46),(.370,-.08,.34),(.440,-.08,.37)))):      # flat scarves, falling from the forearms and lifting at the ends
        P=[np.array((s*w[0],w[1]*3.2,w[2])) for w in a];pq=(x,y*3.2,z)
        for i,(m,n) in enumerate(zip(P,P[1:])):d=U(d,cap(pq,m,n,.046+.004*i,.050+.003*i)*.55,.010)
    for k in(-1,0,1):d=U(d,cap(p,(.06+.045*k,.128,.94),(.01+.06*k,.160,.34-.07*k),.016,.009),.03)                                                                     # skirt pleats in front
    d=U(d,ell(p,(0,.085,1.285),(.075,.050,.012)),.012)
    h=HD((x,(y-.012),z-1.555));hair=ell(p,(0,-.022,1.605),(.084,.102,.092));hair=D(hair,np.maximum(np.maximum(ax-.060,z-1.620+5*x*x),-(y-.0)),.008);hair=np.maximum(hair,-(z-1.49));hair=U(hair,cap(p,(0,-.035,1.69),(0,-.040,1.775),.040,.034),.02);hair=U(hair,ell(p,(0,.045,1.680),(.042,.020,.040)),.012);hair=U(hair,cap(q,(.072,-.03,1.53),(.110,-.02,1.32),.020,.014),.02)
    return U(np.minimum(U(d,hair,.012),h),lotus(p,-.15,.275),.012)
def rock(seed,R,Hh):
    r=np.random.default_rng(seed);W=r.normal(size=(18,3));W/=np.linalg.norm(W,axis=1)[:,None];F=np.r_[r.uniform(1.6,3.2,6),r.uniform(4,7,6),r.uniform(9,15,6)];ph=r.uniform(0,6.28,18)
    def f(p):
        x,y,z=p;n=sum((.34/F[i]**.95)*np.abs(np.sin((W[i,0]*x+W[i,1]*y+W[i,2]*z)*F[i]+ph[i])) for i in range(18));t=np.clip(z/Hh,0,1);rr=R*(1-.46*t**1.3);d=(np.sqrt((x/1.05)**2+(y/.92)**2)-rr)*.75
        return np.maximum(U(d,z-Hh,.35) if 0 else np.maximum(d,z-Hh),-z-.3)*.8+n*.9-.33
    return f
def main(V,Q):          # keep the largest connected piece
    l=np.arange(len(V))
    while 1:
        m=l[Q].min(1);n=l.copy();np.minimum.at(n,Q.ravel(),np.repeat(m,4));n=n[n]
        if (n==l).all():break
        l=n
    k=np.bincount(l).argmax();o=l==k;i=np.cumsum(o)-1;return V[o],i[Q[o[Q[:,0]]]]
def save(name,fn,lo,hi,h,n):
    V,Q=nets(fn,lo,hi,h);V,Q=main(V,Q);T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]);me=bpy.data.meshes.new('t');me.from_pydata(V.tolist(),[],T.tolist());ob=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(ob);m=ob.modifiers.new('d','DECIMATE');m.ratio=min(1,n/len(T));m.use_collapse_triangulate=True
    e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();v=np.array([w.co[:] for w in e.vertices],np.float32);t=np.array([w.vertices[:] for w in e.loop_triangles],np.int32);np.savez(f'{OUT}/{name}.npz',v=v,t=t);print(name,len(T),'->',len(t),v.min(0).round(2),v.max(0).round(2))
if __name__=='__main__':
    OUT=sys.argv[sys.argv.index('--')+1];os.makedirs(OUT,exist_ok=True);w=sys.argv[sys.argv.index('--')+2]
    if w=='a':save('kannon_y',yoshiwara,(-.36,-.36,-.18),(.36,.36,1.85),.0075,16000)
    if w=='b':save('kannon_t',tobita,(-.50,-.36,-.18),(.50,.36,1.86),.0075,16000)
    if w=='c':save('mound',rock(5,2.30,4.1),(-3.,-2.8,-.3),(3.,2.8,4.5),.075,9000);[save('rock%d'%i,rock(20+i,2.1,2.2+.5*i),(-2.9,-2.7,-.3),(2.9,2.7,3.8),.16,700) for i in range(3)]      # the three small rocks are scaled down where they are used
