"""Present-day Yoshiwara at walking height: the Benten memorial, the shrine, the Mikaeri willow, real sidewalks, house fronts and people.
Places: PLATEAU footprints, GSI address points. Looks: after visitors' photographs, simplified. Sizes marked est. are judged by eye."""
from kit import *
TR=json.load(open(D+'/traffic.json'));CUT=[];SOLID=[];FREE=[];LAMP=[]
STO=(.86,.85,.81);RED=(.92,.16,.07)
DROP={'bldg_cdb7c657-1f0c-482d-8b67-055215c3fc8f','bldg_772c6543-3124-4a5b-9440-0f4c7dede933','bldg_626bcbcd-6256-45c8-8416-0f1d3e02d0bf','bldg_fcfffdad-241e-4ee9-b5dd-5765d77f2428'}      # boxes replaced by the shrine hall, its forecourt, the Kannon mound and the Benten hall
# ---------- the two grounds
JO=np.array((-193.05,-153.15));J=frame(JO,(.63,-.77));BO=np.array((-220.6,-275.6));BE=np.array((.97,-.243));BN=np.array((.243,.97));b_=lambda s,t:BO+BE*s+BN*t
def inj(x,y):q=np.array((x,y))-JO;a,o=q@J.d,q@J.n;return -6.6<a<7.4 and -15.2<o<11.4
def inb(x,y):q=np.array((x,y))-BO;s,t=q@BE/(1),q@BN;return -.3<s<20 and -.3<t<16.2
def skip_tree(x,y):return inj(x,y) or inb(x,y)
def torii(c,ax,w,h,m='stone',col=STO,plate=None):
    """stone torii: two posts, a curved top beam, a tie beam"""
    g=gz(*c);ax=np.array(ax);n=np.array((ax[1],-ax[0]));q=lambda s,z,o=0:(*(np.array(c)+ax*s+n*o),g+z)
    for s in(-1,1):rod(m,q(s*w/2*1.05,-.2),q(s*w/2*.95,h*.93),.17,.14,col,12);rod(m,q(s*w/2*1.05,0),q(s*w/2*1.05,.16),.25,.24,col,12)
    beam(m,q(-w/2-.38,h*.74),q(w/2+.38,h*.74),.14,.20,col,caps=True);beam(m,q(0,h*.78),q(0,h*.94),.16,.30,col)
    X=np.linspace(-w/2-.62,w/2+.62,9)
    for a,b in zip(X,X[1:]):
        f=lambda s:h*.97+.16*(abs(s)/(w/2))**2.2
        beam(m,q(a,f(a)),q(b,f(b)),.20,.20,col,caps=True);beam(m,q(a,f(a)+.17),q(b,f(b)+.17),.30,.14,col,caps=True)
def nobori(k,x,y,d,h=3.0):
    """banner on a pole; d = direction the cloth hangs towards"""
    g=gz(x,y);d=np.array(d,float);rod('metal',(x,y,g),(x,y,g+h+.25),.016,.013,(.85,.86,.88),6);rod('metal',(x,y,g+h+.1),(x+d[0]*.66,y+d[1]*.66,g+h+.1),.010,.010,(.85,.86,.88),5);n=np.array((-d[1],d[0]));S=6;w=.60;L=h*.78
    for i in range(S):
        f=lambda t:.05*math.sin(3.1*t+x)*t;a,b=i/S,(i+1)/S;q=lambda u,t:(*(np.array((x,y))+d*(.04+u*w)+n*(f(t)*(.4+u))),g+h+.06-L*t);e=.03;u0,u1=(k+e)/16,(k+1-e)/16;V=lambda t:(16-e-(4-2*e)*t)/16
        Q=[q(0,b),q(1,b),q(1,a),q(0,a)];UV=[(u0,V(b)),(u1,V(b)),(u1,V(a)),(u0,V(a))];of=lambda s_:[(p[0]+n[0]*s_,p[1]+n[1]*s_,p[2]) for p in Q];face('today',of(-.004),UV,W3);face('today',of(.004)[::-1],[(u1+u0-u,v) for u,v in UV][::-1],W3)   # lettered on both faces
def stele(c,out,w,h,k,col=(.45,.44,.42),th=.22,base=.25):
    """upright stone with a rounded top; k = column of today.jpg with its lettering"""
    F=frame(c,out);g=gz(*c);box('stone',c,F.d,F.n,w*.72,th*1.3,g-.1,g+base,np.array(col)*.9);T=[(-w/2,0),(w/2,0),(w/2*.96,h*.86),(w/2*.66,h*.97),(0,h),(-w/2*.72,h*.96),(-w/2*.97,h*.84)]
    for o,sg in((th/2,1),(-th/2,-1)):P=[F.P(a,o,g+base+z) for a,z in T];face('stone',P if sg>0 else P[::-1],[(a,z) for a,z in T],col)
    for (a,z),(b,y) in zip(T,T[1:]+T[:1]):face('stone',[F.P(a,-th/2,g+base+z),F.P(b,-th/2,g+base+y),F.P(b,th/2,g+base+y),F.P(a,th/2,g+base+z)],[(0,0),(.4,0),(.4,.2),(0,.2)],np.array(col)*.9)
    if k is not None:a=w*.36;hh=min(h*.80,a*8);z0=g+base+h*.05;pic((k,12,k+1,16),[F.P(-a,th/2+.008,z0),F.P(a,th/2+.008,z0),F.P(a,th/2+.008,z0+hh),F.P(-a,th/2+.008,z0+hh)])
    SOLID.append((*c,max(w*.7,.4)))
def board(c,out,k,w=.95,h=1.25,z=.75):
    F=frame(c,out);g=gz(*c);[F.v('metal',a,0,g-.1,g+z+h,.06,.06,(.55,.56,.56)) for a in(-w/2,w/2)];box('metal',c,F.d,F.n,w/2,.03,g+z,g+z+h,(.66,.67,.66),bot=True);pic((10+3*k,12,13+3*k,16),[F.P(-w/2+.04,.035,g+z+.04),F.P(w/2-.04,.035,g+z+.04),F.P(w/2-.04,.035,g+z+h-.04),F.P(-w/2+.04,.035,g+z+h-.04)]);SOLID.append((*c,.5))
def toro(c,h=1.7):                                           # stone lantern
    x,y=c;g=gz(x,y);k=h/1.7;rod('stone',(x,y,g-.1),(x,y,g+.22*k),.34*k,.30*k,STO,6);rod('stone',(x,y,g+.22*k),(x,y,g+.92*k),.13*k,.12*k,STO,10);rod('stone',(x,y,g+.92*k),(x,y,g+1.05*k),.18*k,.30*k,STO,6);rod('lamp',(x,y,g+1.05*k),(x,y,g+1.32*k),.16*k,.16*k,(.9,.78,.58),6);[rod('stone',(x+.19*k*math.cos(a),y+.19*k*math.sin(a),g+1.05*k),(x+.19*k*math.cos(a),y+.19*k*math.sin(a),g+1.32*k),.035*k,.035*k,STO,4) for a in np.arange(6)*1.047];rod('stone',(x,y,g+1.32*k),(x,y,g+1.52*k),.42*k,.10*k,STO,6);rod('stone',(x,y,g+1.52*k),(x,y,g+1.70*k),.09*k,.02*k,STO,8);SOLID.append((x,y,.45))
def fence(p,q,m='stone',col=STO,h=1.1,st=.42,w=.15,gap=None):   # row of square posts with a rail (tamagaki)
    p,q=np.array(p),np.array(q);l=np.hypot(*(q-p));d=(q-p)/l;n=np.array((-d[1],d[0]));g=lambda s:gz(*(p+d*s));beam(m,(*p,g(0)+.10),(*q,g(l)+.10),w*1.7,.28,col,caps=True);beam(m,(*p,g(0)+h*.80),(*q,g(l)+h*.80),w*.6,w*.8,col,caps=True)
    for i in range(int(l/st)+1):c=p+d*min(i*st,l);box(m,c,d,n,w/2,w/2,g(0)+.2,g(0)+h*(1.12 if i%6==0 else 1),col)
    for s in np.arange(.2,l,.5):SOLID.append((*(p+d*s),.32))
def picket(p,q,h,col,m='cloth',st=.16,w=.05):                 # light garden fence
    p,q=np.array(p),np.array(q);l=np.hypot(*(q-p));d=(q-p)/l
    for z in(h*.35,h*.78):beam(m,(*p,gz(*p)+z),(*q,gz(*q)+z),.035,.05,col)
    for i in range(int(l/st)+1):c=p+d*min(i*st,l);rod(m,(*c,gz(*c)-.05),(*c,gz(*c)+h*rl.uniform(.94,1.04)),w/2,w/2,np.array(col)*rl.uniform(.85,1.1),5)
def flags(P,w,col=(.80,.79,.75),m='ishi',dz=.07):           # paving along a line
    for a,b in zip(P,P[1:]):
        a,b=np.array(a,float),np.array(b,float);l=np.hypot(*(b-a));d=(b-a)/l;n=np.array((-d[1],d[0]));k=max(1,round(l/2))
        for i in range(k):Q=[a+(b-a)*i/k-n*w/2,a+(b-a)*(i+1)/k-n*w/2,a+(b-a)*(i+1)/k+n*w/2,a+(b-a)*i/k+n*w/2];face(m,[(*q,gz(*q)+dz) for q in Q],[(q[0]/2.4,q[1]/2.4) for q in Q],col)
def floor(Q,col,m='conc',dz=.045,n=6):                       # a quadrilateral of ground, cut fine enough to lie on the terrain
    A,B_,C,E=map(np.array,Q);f=lambda u,v:(A*(1-u)+B_*u)*(1-v)+(E*(1-u)+C*u)*v
    for i in range(n):
        for j in range(n):P=[f(i/n,j/n),f((i+1)/n,j/n),f((i+1)/n,(j+1)/n),f(i/n,(j+1)/n)];k=rl.uniform(.93,1.05);face(m,[(*p,gz(*p)+dz) for p in P],[(p[0]/2.4,p[1]/2.4) for p in P],np.array(col)*k)
def chochin(x,y,z,R=.17,H_=.24):                            # red paper lantern with the shrine's name
    n=10;an=[i*2*math.pi/n for i in range(n+1)]
    for (r0,h0),(r1,h1) in zip(((.55,-1),(.95,-.6),(1,0),(.95,.6)),((.95,-.6),(1,0),(.95,.6),(.55,1))):
        for i in range(n):
            V=lambda h:(12.05+1.9*(h+1)/2)/16;U=lambda j:(8.03+1.94*j/n)/16;face('todayl',[(x+R*r*math.cos(an[j]),y+R*r*math.sin(an[j]),z+h*H_) for r,j,h in((r0,i,h0),(r0,i+1,h0),(r1,i+1,h1),(r1,i,h1))],[(U(i),V(h0)),(U(i+1),V(h0)),(U(i+1),V(h1)),(U(i),V(h1))],W3)
def jizo(c,out,h=.85):
    x,y=c;g=gz(x,y);k=h/.85;F=frame(c,out);box('stone',c,F.d,F.n,.26,.22,g-.1,g+.34,STO);z=g+.34;rod('stone',(x,y,z),(x,y,z+.42*k),.15*k,.12*k,(.55,.54,.51),10);rod('stone',(x,y,z+.42*k),(x,y,z+.52*k),.12*k,.06*k,(.55,.54,.51),10);[rod('stone',(x,y,z+(.50+a)*k),(x,y,z+(.50+b)*k),r0*k,r1*k,(.60,.59,.56),10) for a,b,r0,r1 in((0,.05,.06,.092),(.05,.14,.092,.090),(.14,.19,.090,.03))];rod('cloth',(x,y,z+.33*k),(x,y,z+.49*k),.165*k,.085*k,(.72,.07,.06),10);SOLID.append((x,y,.4))
def jinja():
    """Yoshiwara Shrine: vermilion hall under a green copper roof, rebuilt in 1968. Footprint PLATEAU; heights and carving est."""
    g=gz(*JO);P=lambda a,o:J.P(a,o,0)[:2];GR=(.47,.64,.54);WL=(.97,.95,.90);V='vermil'
    floor([P(-4.6,11.2),P(7.2,11.2),P(7.2,-2),P(-4.6,-2)],(.62,.60,.56));flags([P(0,11.3),P(0,1.4)],2.6)
    box('stone',J.P(0,-5,0)[:2],J.d,J.n,4.0,4.0,g-.2,g+.55,STO);box('stone',J.P(0,-11.6,0)[:2],J.d,J.n,2.8,3.0,g-.2,g+.8,STO);[box('stone',J.P(0,.55-i*.32,0)[:2],J.d,J.n,1.9,.5,g,g+.18*(i+1),STO) for i in range(3)]
    z=g+.55;ze=z+3.0;a0,a1,oF,oB=-2.9,2.9,-2.9,-7.3
    for a in(a0,-1.1,1.1,a1):
        for o in(oF,oB):J.v(V,a,o,z,ze,.24,.24,W3)
    for o in(-4.4,-5.9):
        for a in(a0,a1):J.v(V,a,o,z,ze,.22,.22,W3)
    for zz,h in((z+.42,.20),(z+2.25,.18),(ze-.06,.26)):
        for o in(oF,oB):J.h(V,a0-.15,a1+.15,o,zz,.18,h,W3)
        for a in(a0,a1):beam(V,J.P(a,oB-.15,zz),J.P(a,oF+.15,zz),.18,h,W3)
    for s,e in((a0,-1.1),(1.1,a1)):                          # white walls with dark lattice windows
        J.rect('shikkui',s,e,oF,z+.4,ze,WL);J.rect('timber',s+.3,e-.3,oF+.02,z+.95,z+2.05,(.16,.12,.10));[J.v('timber',s+.3+(e-s-.6)*i/9,oF+.05,z+.95,z+2.05,.035,.04,(.10,.08,.07)) for i in range(10)];[J.h('timber',s+.3,e-.3,oF+.05,z+.95+1.1*i/4,.03,.035,(.10,.08,.07)) for i in range(5)];J.rect('shikkui',s,e,oB,z+.4,ze,WL)
    J.rect('shikkui',-1.1,1.1,oB,z+.4,ze,WL);J.flat('timber',a0,a1,oB,oF,z+.42,(.62,.48,.36));J.rect('hall',-1.0,1.0,oB+.3,z+.5,ze-.3,(.95,.78,.50));box('timber',J.P(0,-6.1,0)[:2],J.d,J.n,.7,.35,z+.42,z+1.25,(.42,.28,.18));rod('gold',J.P(0,-6.1,z+1.25),J.P(0,-6.1,z+1.75),.22,.22,W3,14)
    for a in(a0,a1):
        for s,e in((oB,-5.9),(-5.9,-4.4),(-4.4,oF)):J.side('shikkui',a,s,e,z+.4,ze,WL);m=(s+e)/2;q=a+(.02 if a>0 else -.02);J.side('timber',q,m-.42,m+.42,z+.95,z+2.05,(.14,.11,.10))
    top=irimoya(J,a0,a1,oF,oB,ze+.1,'metal',GR,1.15,.60,.46)
    for a in(a0-.05,a1+.05):pass
    # porch in front with its own curved gable, and a second gable on the main roof behind it
    for a in(-1.55,1.55):J.v(V,a,-.35,g+.12,z+2.55,.26,.26,W3);rod('stone',J.P(a,-.35,g),J.P(a,-.35,g+.16),.26,.24,STO,10);beam(V,J.P(a,-.35,z+2.35),J.P(a,oF,z+2.6),.15,.24,W3)
    J.h(V,-1.95,1.95,-.35,z+2.35,.20,.28,W3);J.h('gold',-1.96,-1.80,-.35,z+2.35,.22,.30,W3);J.h('gold',1.80,1.96,-.35,z+2.35,.22,.30,W3);J.h(V,-1.7,1.7,-.35,z+2.62,.16,.16,W3)
    def hafu(w,o0,o1,zb,hh,n=12):                            # roof with the swelling-then-flaring gable line
        f=lambda u:hh*(math.cos(min(abs(u),1)*math.pi)*.5+.5)**.85+.10*abs(u)**3
        for i in range(n):
            u,v=i/n*2-1,(i+1)/n*2-1
            for dz,c,m in((0,GR,'metal'),(-.10,(.60,.46,.36),'timber')):face(m,[J.P(u*w,o0,zb+f(u)+dz),J.P(v*w,o0,zb+f(v)+dz),J.P(v*w,o1,zb+f(v)+dz),J.P(u*w,o1,zb+f(u)+dz)],[(u,0),(v,0),(v,(o0-o1)/3),(u,(o0-o1)/3)],c)
            beam(V,J.P(u*w,o0-.02,zb+f(u)-.10),J.P(v*w,o0-.02,zb+f(v)-.10),.08,.22,W3);beam('metal',J.P(u*w,o0+.02,zb+f(u)+.03),J.P(v*w,o0+.02,zb+f(v)+.03),.10,.10,GR)
            if abs(u)<.8 and abs(v)<.8:face('shikkui',[J.P(u*w,o0-.16,zb+.02),J.P(v*w,o0-.16,zb+.02),J.P(v*w,o0-.16,zb+f(v)-.14),J.P(u*w,o0-.16,zb+f(u)-.14)],[(0,0),(.2,0),(.2,.3),(0,.3)],WL)
        beam('metal',J.P(0,o0+.1,zb+hh+.10),J.P(0,o1,zb+hh+.10),.20,.20,np.array(GR)*.8,caps=True);beam('gold',J.P(0,o0+.04,zb+hh-.62),J.P(0,o0+.04,zb+hh-.20),.26,.05,W3,up=J.up);beam('metal',J.P(0,o0+.12,zb+hh+.12),J.P(0,o0+.12,zb+hh+.62),.30,.10,np.array(GR)*.75,up=J.up,caps=True)
    hafu(2.55,.55,-2.9,z+2.78,.78);hafu(1.9,-1.9,-4.6,ze+.85,.92)
    for i in range(7):chochin(*J.P(-1.26+i*.42,-.15,z+1.98))
    J.h('timber',-1.5,1.5,-.15,z+2.27,.05,.05,DK);rod('cloth',J.P(0,-.9,z+.8),J.P(0,-.9,z+2.2),.045,.045,(.80,.10,.10),8);box('timber',J.P(0,-1.35,0)[:2],J.d,J.n,.75,.30,g+.55,g+1.15,(.50,.34,.22));[J.h('timber',-.7,.7,-1.6+i*.12,g+1.17,.05,.04,(.40,.27,.18)) for i in range(5)];pic((0,3.6,4,5.1),[J.P(a,-.20,zz) for a,zz in((-.62,z+2.50),(.62,z+2.50),(.62,z+2.96),(-.62,z+2.96))])
    for sg in(-1,1):                                         # railing round the veranda
        L=[J.P(sg*1.95,-1.05,z),J.P(sg*3.85,-1.05,z),J.P(sg*3.85,-8.6,z)]
        for p,q in zip(L,L[1:]):
            for h in(.25,.48,.72):beam(V,(p[0],p[1],z+h),(q[0],q[1],z+h),.06,.07,W3)
            m=int(math.dist(p,q)/.95)+1;[rod(V,(*(np.array(p[:2])+(np.array(q[:2])-p[:2])*i/m),z),(*(np.array(p[:2])+(np.array(q[:2])-p[:2])*i/m),z+.82),.05,.05,W3,8) for i in range(m+1)];rod('gold',(*p[:2],z+.82),(*p[:2],z+.98),.06,.02,W3,8)
    b=frame(J.P(0,-10.3,0)[:2],J.n);box('shikkui',J.P(0,-12.3,0)[:2],J.d,J.n,1.7,1.9,g+.8,g+3.9,WL);[J.v(V,a,o,g+.8,g+3.95,.2,.2,W3) for a in(-1.7,1.7) for o in(-10.5,-14.1)];slope(b,'metal',-2.3,2.3,1.0,g+3.75,-2.0,g+5.3,GR);slope(b,'metal',-2.3,2.3,-5.0,g+3.75,-2.0,g+5.3,GR);b.h('metal',-2.4,2.4,-2.0,g+5.42,.3,.34,np.array(GR)*.8)
    for s in(-1,1):b.side('shikkui',s*1.7,-3.9,-.1,g+3.7,g+4.0,WL);face('shikkui',[b.P(s*1.72,.0,g+3.9),b.P(s*1.72,-4,g+3.9),b.P(s*1.72,-2.,g+5.05)],[(0,0),(1,0),(.5,.5)],WL)
    box('shikkui',J.P(-4.5,-8.9,0)[:2],J.d,J.n,1.4,2.5,g-.2,g+2.7,(.90,.87,.80));slope(J,'metal',-6.1,-2.9,-6.2,g+2.7,-8.9,g+3.5,(.58,.36,.30));slope(J,'metal',-6.1,-2.9,-11.6,g+2.7,-8.9,g+3.5,(.58,.36,.30))      # office behind (est.)
    SOLID.extend([(*J.P(a,o,0)[:2],.9) for a in np.arange(-3.6,3.7,.9) for o in np.arange(-14.5,-1.4,.9)]+[(*J.P(a,-.35,0)[:2],.5) for a in(-1.55,1.55)])
    torii(P(0,9.2),J.d,3.3,3.5);stele(P(3.1,9.9),J.n,.62,3.0,5,(.66,.62,.56),.5,.2);fence(P(3.9,10.7),P(7.2,10.7));fence(P(-4.4,10.7),P(-2.3,10.7));nobori(0,*P(2.25,8.3),J.n);nobori(0,*P(-2.2,4.0),J.n,2.7);nobori(2,*P(-3.0,2.2),J.n,2.5);nobori(0,*P(2.3,2.6),J.n,2.7);toro(P(2.9,1.1));toro(P(-2.9,1.1))
    tree(*P(-3.3,7.4),g,6.2,(.30,.42,.17));[beam('timber',J.P(-3.3+a,7.4+b,g),J.P(-3.3+a*.3,7.4+b*.3,g+1.7),.07,.07,(.62,.50,.38)) for a,b in((-.8,.5),(.8,.5),(0,-.9))];F=J;box('timber',P(-2.35,8.3),J.d,J.n,.17,.03,g+.7,g+1.6,(.6,.45,.3),bot=True);pic((8,14,9,16),[J.P(a,8.34,zz) for a,zz in((-2.51,g+.72),(-2.19,g+.72),(-2.19,g+1.58),(-2.51,g+1.58))]);J.v('timber',-2.35,8.28,g,g+.75,.06,.06,MD);SOLID.append((*P(-3.3,7.4),.5))
    o=P(5.6,2.6);K=frame(o,-J.d);gg=gz(*o);box('stone',o,K.d,K.n,.75,.65,gg-.1,gg+.45,STO);box('timber',o,K.d,K.n,.42,.36,gg+.45,gg+1.25,(.55,.38,.26));slope(K,'metal',-.72,.72,.72,gg+1.22,0,gg+1.72,GR,.06);slope(K,'metal',-.72,.72,-.72,gg+1.22,0,gg+1.72,GR,.06);pic((9,14,10,16),[K.P(a,.38,zz) for a,zz in((-.14,gg+.60),(.14,gg+.60),(.14,gg+1.18),(-.14,gg+1.18))]);SOLID.append((*o,.9))      # o-ana-sama, the earth-spirit shrine (est.)
    for a,o_ in((6.6,.4),(6.7,4.6),(6.6,6.6),(4.4,-.6),(6.6,8.6),(-4.0,4.2),(-4.2,5.6),(-4.1,9.4)):shrub(*P(a,o_),gz(*P(a,o_)),rl.uniform(.35,.55))
    tree(*P(6.3,-3.6),g,5.6);LAMP.extend([(*P(0,1.0),g-2.5),(*P(0,7.5),g-1.9)]);FREE.append(('j',))
def benten():
    """Yoshiwara Benzaiten: what is left of the pond, and the Kannon raised in 1926 for those who died there in the 1923 fire"""
    S=b_;BK=(.13,.125,.13);g=gz(*S(9,8));nS=-BN
    floor([S(.2,.2),S(19.6,.2),S(19.2,15.6),S(.2,15.8)],(.30,.27,.20),n=9);flags([S(-.6,6.6),S(16.5,6.4)],1.9);flags([S(9.4,6.8),S(9.4,8.1)],3.4);flags([S(15,5.9),S(15,5.3)],3.2)
    fence(S(.35,.5),S(.35,4.75));fence(S(.35,8.5),S(.35,15.6));fence(S(.6,.35),S(5.6,.35))
    for t in(5.05,8.15):c=S(.35,t);gg=gz(*c);box('stone',c,BE,BN,.24,.24,gg-.2,gg+2.5,(.70,.68,.63));box('stone',c,BE,BN,.36,.36,gg+2.5,gg+2.62,STO);box('lamp',c,BE,BN,.18,.18,gg+2.62,gg+2.96,(.9,.8,.6));rod('stone',(*c,gg+2.96),(*c,gg+3.25),.44,.06,STO,6);SOLID.append((*c,.5))
    torii(S(3.3,6.55),BN,2.7,3.0)
    for s,t,k in((-.05,4.4,0),(-.05,8.9,0),(1.6,5.05,0),(1.6,8.1,0),(5.2,5.0,0),(5.2,8.2,0),(12.4,7.9,0),(18.2,6.9,0)):nobori(k,*S(s,t),BN if t>6.6 else -BN,2.9)
    for t in(5.25,7.95):picket(S(.9,t),S(5.4,t),.72,(.82,.08,.05));picket(S(5.5,t),S(7.1 if t>6.6 else 11.6,t),.62,(.66,.56,.34),'bamboo',.24,.06)
    for s0,s1,t in((.9,7.0,5.25),(.9,7.0,7.95)):SOLID.extend([(*S(s,t),.25) for s in np.arange(s0,s1,.4)])
    # the mound and the statue
    c=S(9.4,10.5);put('mound','rock',(*c,g-.1),(1.0,1.0,1.0),math.atan2(-nS[0],nS[1]),(.20,.185,.18));box('rock',c,BE,BN,.42,.40,g+3.2,g+3.78,(.20,.19,.18));vd=lambda v:.62+.75*np.clip((v[:,2]+.1)/1.9,0,1)+.18*np.sin(v[:,0]*31+v[:,2]*17)
    put('kannon_y','bronze',(*c,g+3.98),(1.25,1.25,1.25),math.atan2(-nS[0],nS[1]),(.17,.29,.25),vd);SOLID.append((*c,2.4))
    f=S(9.4,8.55);rod('rock',(*f,g),(*f,g+.95),.55,.42,(.2,.19,.18),9);rod('bronze',(*f,g+.95),(*f,g+1.10),.30,.44,(.42,.44,.34),14);rod('gold',(*f,g+1.10),(*f,g+1.34),.05,.012,W3,8)
    for s in(-.85,.85):
        q=S(9.4+s,8.9);rod('bronze',(*q,g),(*q,g+.95),.16,.10,(.16,.15,.14),10);rod('bronze',(*q,g+.95),(*q,g+1.35),.10,.20,(.16,.15,.14),10)
        for i in range(54):a=rl.uniform(0,6.28);r_=rl.uniform(0,.23);w=q+np.array((math.cos(a),math.sin(a)))*r_;zf=g+1.60-1.9*r_**2+rl.uniform(-.06,.05);rod('cloth',(*w,zf),(*w,zf+.022),.018,.036,[(.95,.94,.88),(.95,.94,.88),(.92,.78,.30)][i%3],7)
        leaves(*q,g+1.38,.22,10,(.22,.36,.14),.6,.10)
    for s in(7.55,11.25):                                    # posts wrapped in blue and purple cloth with a roofed lantern each, a banner behind
        q=S(s,8.35);box('cloth',q,BE,BN,.07,.07,g,g+2.1,(.20,.12,.46));box('timber',q,BE,BN,.24,.24,g+2.0,g+2.06,DK);K=frame(q,nS);slope(K,'metal',-.5,.5,.5,g+2.62,0,g+2.98,(.34,.50,.42),.05);slope(K,'metal',-.5,.5,-.5,g+2.62,0,g+2.98,(.34,.50,.42),.05);[beam('timber',K.P(a,o,g+2.06),K.P(a,o,g+2.64),.04,.04,DK) for a in(-.22,.22) for o in(-.22,.22)];chochin(*q,g+2.32,.17,.25);nobori(1,*S(s+(.35 if s<9 else -.35),9.1),-BE if s<9 else BE,3.9);SOLID.append((*q,.35))
    q=S(6.9,9.0);K=frame(q,nS);box('bamboo',q,K.d,K.n,.55,.34,g,g+.80,(.62,.56,.42));box('cloth',q,K.d,K.n,.57,.36,g,g+.22,(.30,.10,.34));[beam('timber',K.P(a,o,g+.8),K.P(a,o,g+1.5),.06,.06,(.35,.24,.16)) for a in(-.5,.5) for o in(-.3,.3)];slope(K,'metal',-.78,.78,.62,g+1.45,0,g+1.85,(.30,.46,.38),.06);slope(K,'metal',-.78,.78,-.62,g+1.45,0,g+1.85,(.30,.46,.38),.06);SOLID.append((*q,.8))
    for i in range(34):a=-.35+i*.118;w=c+2.75*(BE*math.cos(a)+BN*math.sin(a));rod('cloth',(*w,g-.05),(*w,g+1.15),.035,.030,np.array((.30,.16,.58))*rl.uniform(.85,1.15),5)
    for z in(.35,.95):[rod('cloth',(*(c+2.75*(BE*math.cos(a)+BN*math.sin(a))),g+z),(*(c+2.75*(BE*math.cos(a+.236)+BN*math.sin(a+.236))),g+z),.025,.025,(.28,.15,.55),5) for a in np.arange(-.35,3.5,.236)]
    stele(S(12.7,9.2),nS,.62,1.55,7,(.24,.24,.25));stele(S(13.6,9.6),nS,.50,1.15,None,(.27,.26,.26));stele(S(12.0,10.1),nS,.42,.95,None,(.30,.29,.28));stele(S(4.3,4.1),BN,.74,1.85,4,(.24,.24,.25));board(S(1.9,4.3),BN,0);jizo(S(7.0,3.9),BN);jizo(S(7.7,3.7),BN,.65);toro(S(2.0,9.6),1.9);toro(S(11.9,4.3),1.5);toro(S(5.9,3.2),1.3)
    # the remaining pond, a few metres across
    o=S(4.3,11.4);R_=lambda a:1+.16*math.sin(2*a+.6)+.09*math.sin(5*a);P=[o+BE*1.75*math.cos(a)*R_(a)+BN*1.25*math.sin(a)*R_(a) for a in np.linspace(0,2*math.pi,29)[:-1]];zw=gz(*o)+.10;face('water',[(*p,zw) for p in P],[(0,0)]*28,(.75,.95,.80));SOLID.append((*o,1.9))
    for i,p in enumerate(P):
        if i%2==0:put('rock%d'%(i//2%3),'rock',(*(o+(p-o)*1.12),zw-.22),np.array((.20,.20,.16))*rl.uniform(.8,1.25),rl.uniform(0,6),np.array((.27,.26,.24))*rl.uniform(.8,1.2))
    for i in range(3):                                       # carp under the surface
        q=o+BE*(-.7+.7*i)+BN*(.3*math.sin(i*2.1));a=rl.uniform(0,6.28);d=np.array((math.cos(a),math.sin(a)));n=np.array((-d[1],d[0]));T=[(.24,0),(.10,.055),(-.12,.03),(-.24,.07),(-.19,0),(-.24,-.07),(-.12,-.03),(.10,-.055)];face('cloth',[(*(q+d*u+n*v),zw+.006) for u,v in T],[(0,0)]*8,[(.82,.20,.08),(.90,.86,.80),(.85,.45,.12)][i])
    for i in range(22):q=S(2.6+rl.uniform(0,3.6),13.2+rl.uniform(-.25,.25));zt=rl.uniform(2.6,4.0);rod('bamboo',(*q,gz(*q)),(*(q+rl.normal(0,.12,2)),gz(*q)+zt),.022,.014,(.52,.56,.26),6);leaves(*q,gz(*q)+zt*.8,.5,9,(.34,.46,.16),1.4,.16)
    # the hall: PLATEAU box 5.0 x 3.4 m, white walls with paintings, red trim
    K=frame(S(15.05,5.25),BN);z=g+.35;W_=(.96,.95,.92);box('stone',S(15.05,3.7),BE,BN,2.75,1.95,g-.1,z,STO);ze=z+2.7;[K.rect('shikkui',a,b,0,z,ze,W_) for a,b in((-2.5,-1.3),(1.3,2.5))];K.rect('shikkui',-2.5,2.5,-3.2,z,ze,W_);[K.side('shikkui',a,-3.2,0,z,ze,W_) for a in(-2.5,2.5)];K.flat('timber',-2.5,2.5,-3.2,0,z+.02,(.55,.42,.32));K.rect('hall',-1.3,1.3,-2.6,z,ze,(.95,.80,.52))
    for a in(-2.5,-1.3,1.3,2.5):K.v('vermil',a,.02,z,ze,.15,.15,W3)
    for zz,h in((z+.1,.16),(ze-.1,.20)):K.h('vermil',-2.55,2.55,.02,zz,.14,h,W3);[beam('vermil',K.P(a,-3.25,zz),K.P(a,.05,zz),.14,h,W3) for a in(-2.5,2.5)];K.h('vermil',-2.55,2.55,-3.22,zz,.14,h,W3)
    gable(K,'kawara',-2.5,2.5,0,-3.2,ze+.05,.46,(.36,.36,.37),.95,.55,'shikkui',W_);pic((4,3.6,8,5.1),[K.P(a,.12,zz) for a,zz in((-.85,ze-.42),(.85,ze-.42),(.85,ze+.10),(-.85,ze+.10))]);box('timber',S(15.05,5.55),BE,BN,.6,.25,g,g+.95,(.45,.30,.19));[chochin(*K.P(a,.45,ze-.35),.19,.27) for a in(-1.75,1.75)];box('timber',S(15.05,3.0),BE,BN,.55,.3,z,z+1.0,(.34,.2,.12));rod('gold',(*S(15.05,3.0),z+1.0),(*S(15.05,3.0),z+1.5),.2,.2,W3,12);rod('cloth',K.P(0,.35,z+.9),K.P(0,.35,ze-.3),.04,.04,(.8,.1,.1),8)
    for a,bx in((-2.5,(0,8.5,6.5,11.5)),(2.5,(8.6,8.5,15.1,11.5))):sg=1 if a>0 else -1;q=a+sg*.02;L=[K.P(q,0-.1,z+.3),K.P(q,-3.1,z+.3),K.P(q,-3.1,z+1.72),K.P(q,-.1,z+1.72)];pic(bx,L if sg>0 else [L[1],L[0],L[3],L[2]])
    SOLID.extend([(*S(s,t),.8) for s in np.arange(12.9,17.4,.8) for t in np.arange(2.4,5.2,.8)])
    a,b=S(5.9,1.0),S(12.2,1.0);M_=frame((a+b)/2,BN);gg=gz(*((a+b)/2));box('shikkui',(a+b)/2,BE,BN,3.15,.10,gg-.1,gg+2.25,(.93,.93,.91));box('vermil',(a+b)/2,BE,BN,3.3,.26,gg+2.25,gg+2.36,W3,bot=True)           # garden wall with paintings on both faces
    pic((0,8.5,8,11.5),[M_.P(x,.11,zz) for x,zz in((-3.0,gg+.1),(3.0,gg+.1),(3.0,gg+2.2),(-3.0,gg+2.2))]);N_=frame((a+b)/2,-BN);pic((8,8.5,16,11.5),[N_.P(x,.11,zz) for x,zz in((-3.0,gg+.1),(3.0,gg+.1),(3.0,gg+2.2),(-3.0,gg+2.2))]);SOLID.extend([(*S(s,1.0),.35) for s in np.arange(5.9,12.3,.4)])
    for s,t,h in((1.9,13.6,8.2),(6.6,14.3,8.8),(11.2,14.2,8.4),(15.2,12.6,7.6),(18.2,9.6,7.8),(2.0,2.3,6.6),(9.9,2.9,6.4),(18.7,2.0,6.2)):q=S(s,t);tree(*q,gz(*q),h,(.24,.35,.13));SOLID.append((*q,.5))
    for i in range(46):
        s,t=rl.uniform(.9,19),rl.uniform(.9,15)
        if 4.6<t<9.2 or math.hypot(s-4.3,t-11.4)<2.4 or math.hypot(s-9.4,t-10.5)<3 or (12<s<18 and t<6) or t<1.6:continue
        q=S(s,t);shrub(*q,gz(*q),rl.uniform(.25,.5),[(.22,.33,.12),(.30,.38,.14),(.18,.28,.12)][i%3])
    LAMP.extend([(*S(9.4,7.2),g-2.3),(*S(15,6.8),g-2.3),(*S(.2,6.6),g-1.9)])
def willow_corner(wx,wy):
    g=gz(wx,wy);c=np.array((wx,wy));U_=np.array(plan.U);V_=np.array(plan.V);out=min((q for q in(U_,-U_,V_,-V_)),key=lambda q:0 if isroad(*(c+q*3)) and not isb(*(c+q*3)) and isroad(*(c+q*6)) else 1);s=np.array((-out[1],out[0]))
    for i in range(12):a=i*math.pi/6;b=a+math.pi/6;beam('stone',(*(c+.95*np.array((math.cos(a),math.sin(a)))),g+.16),(*(c+.95*np.array((math.cos(b),math.sin(b)))),g+.16),.16,.24,STO)
    [shrub(*(c+rl.uniform(-.5,.5,2)),g+.1,.24) for _ in range(5)];SOLID.append((*c,.95));stele(c+out*.35+s*1.55,out,.58,1.75,3,(.56,.55,.52));board(c+out*.3-s*1.75,out,1,.72,.95);return out
def gateposts(free):
    """slender lamp standards with the gate's name where the great gate stood (form est.)"""
    for a,b in((-44,6.3),(-44,-6.3)):
        sg=1 if b>0 else -1;q=next((np.array(plan.W(a,sg*o)) for o in(6.8,6.2,5.6,5.,4.4,3.8,3.2) if free(*plan.W(a,sg*o))),None)
        if q is None:continue
        g=gz(*q);U_=np.array(plan.U);F=frame(q,-U_);rod('iron',(*q,g),(*q,g+.5),.20,.17,(.7,.7,.72),12);rod('iron',(*q,g+.5),(*q,g+5.0),.085,.07,(.7,.7,.72),12);rod('lamp',(*q,g+5.05),(*q,g+5.5),.15,.24,(.95,.86,.70),10);rod('iron',(*q,g+5.5),(*q,g+5.72),.28,.05,(.7,.7,.72),10)
        for n in(-U_,U_):K=frame(q+n*.1,n);pic((6,12,7,16),[K.P(x,0,z) for x,z in((-.24,g+2.1),(.24,g+2.1),(.24,g+4.1),(-.24,g+4.1))])
        LAMP.append((*q,g));SOLID.append((*q,.35))
# ---------- streets
def inside(P,x,y):
    c=False
    for (a,b),(d,e) in zip(P,P[1:]+P[:1]):
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a:c=not c
    return c
class Index:
    def __init__(s,fs):s.c={};[s.add(q) for q in TR if q['f'] in fs]
    def add(s,q):
        P=q['r'][0];xs,ys=zip(*P)
        for i in range(int(min(xs)//12),int(max(xs)//12)+1):
            for j in range(int(min(ys)//12),int(max(ys)//12)+1):s.c.setdefault((i,j),[]).append(P)
    def hit(s,x,y):return any(inside(P,x,y) for P in s.c.get((int(x//12),int(y//12)),()))
WALK,CAR,CROSS=Index((2000,)),Index((1000,1020)),Index((1020,));KB=.10
def lift(x,y):return KB if WALK.hit(x,y) else 0.
def streets():
    n=[0,0,0]
    def sub(t,k=0):
        l=[math.dist(t[i][:2],t[(i+1)%3][:2]) for i in range(3)];i=int(np.argmax(l))
        if l[i]<4.2 or k>9:return[t]
        a,b,c=t[i],t[(i+1)%3],t[(i+2)%3];m=((a[0]+b[0])/2,(a[1]+b[1])/2);return sub((a,m,c),k+1)+sub((m,b,c),k+1)
    for q in TR:
        R=[clean(r) for r in q['r']];P=R[0]
        if len(P)<3 or abs(area(P))<.5:continue
        if area(P)<0:P=P[::-1]
        R[0]=P
        if q['f']==2000:
            k=rl.uniform(.94,1.04);col=np.array((.80,.78,.74) if min(math.hypot(*np.subtract(p,plan.W(95,0))) for p in P)<190 else (.74,.73,.71))*k
            for t in tess(R):
                for u in sub([tuple(p) for p in t]):u=ccw(list(u));face('ishi',[(*p,gz(*p)+KB) for p in u],[(p[0]/2.4,p[1]/2.4) for p in u],col);n[0]+=1
            for a,b in zip(P,P[1:]+P[:1]):
                l=math.dist(a,b)
                if l<.3:continue
                a,b=np.array(a),np.array(b);d=(b-a)/l;o=np.array((d[1],-d[0]));m=(a+b)/2+o*.35
                if not CAR.hit(*m):continue
                for i in range(max(1,round(l/4))):
                    k_=max(1,round(l/4));u,v=a+(b-a)*i/k_,a+(b-a)*(i+1)/k_;beam('stone',(*u,gz(*u)+KB-.06),(*v,gz(*v)+KB-.06),.17,.17,(.70,.69,.66));n[1]+=1
                    if l>1.5 and not CROSS.hit(*((u+v)/2+o*.6)):w=.065;c0,c1=u+o*.55,v+o*.55;face('enamel',[(*(p+o*s),gz(*p)+.035) for p,s in((c0,-w),(c0,w),(c1,w),(c1,-w))],[(0,0)]*4,(.80,.80,.78));n[2]+=1
        elif q['f']==1000 and len(P)>3:
            bb=obb(P);e,nn=bb[1],bb[2];L1,L2=bb[4]-bb[3],bb[6]-bb[5];x0,ym=bb[3],(bb[5]+bb[6])/2
            if L2>L1:e,nn=nn,e;L1,L2=L2,L1;x0,ym=bb[5],(bb[3]+bb[4])/2
            if L1>9 and 5.2<L2<20 and abs(area(P))>.8*L1*L2:
                for i in range(int(L1/(6 if L2<9 else 3))):
                    s=x0+1+i*(6 if L2<9 else 3);a,b=e*s+nn*ym,e*min(s+3,x0+L1)+nn*ym;face('enamel',[(*(p+nn*w),gz(*p)+.035) for p,w in((a,-.07),(b,-.07),(b,.07),(a,.07))],[(0,0)]*4,(.82,.81,.78) if L2<12 else (.86,.66,.20));n[2]+=1
    print('sidewalk pieces, kerbs, painted lines',n)
def zebra():                                                 # crossings of the Yoshiwara-omon junction, seen on the GSI photo
    c=np.array(plan.W(-146,-45));X=min((q for q in TR if q['f']==1020),key=lambda q:0 if inside(q['r'][0],*c) else 1e3+math.dist(np.mean(q['r'][0],0),c));P=[np.array(p) for p in clean(X['r'][0])];k=0
    if area([tuple(p) for p in P])<0:P=P[::-1]
    for a,b in zip(P,P[1:]+P[:1]):
        l=np.hypot(*(b-a));d=(b-a)/l;o=np.array((d[1],-d[0]))
        if l<9 or not CAR.hit(*((a+b)/2+o*2)):continue
        for s in np.arange(1.2,l-1.4,.95):
            q=a+d*s+o*.5;face('enamel',[(*p,gz(*p)+.038) for p in(q,q+d*.48,q+d*.48+o*3.4,q+o*3.4)],[(0,0)]*4,(.84,.84,.82));k+=1
        for s in(1.0,):q=a+d*1.2+o*4.9;w=q+d*(l-2.6);face('enamel',[(*p,gz(*p)+.038) for p in(q,w,w+o*.38,q+o*.38)],[(0,0)]*4,(.84,.84,.82))
    print('zebra bars',k)
def fronts(WF,free):
    """balconies, canopies, signs, drink machines and pots on street walls near the old quarter: typical things, invented places"""
    n=dict(bal=0,can=0,sign=0,vend=0,pot=0,bike=0);r=np.random.default_rng(5);TN=[(.55,.16,.12),(.12,.26,.20),(.16,.20,.34),(.70,.62,.48),(.34,.34,.36)]
    for p,q,nr,g,split,top,kind,use,fh,bays in WF:
        d=(q-p);l=float(np.hypot(*d));d/=l;F=Fr(p,q,nr);mid=(p+q)/2
        if kind=='apt' and l>5 and top-split>2.4:            # one balcony band to every floor
            cb=np.array((.90,.89,.86))*r.uniform(.8,1);dp=.75 if not isb(*(mid+nr*1.5)) else .35;solid_=r.random()<.6;z=split
            while z+2.2<top+.3:
                a,b=.25,l-.25;box('conc',F.P((a+b)/2,dp/2,0)[:2],F.d,F.n,(b-a)/2,dp/2,z-.08,z+.06,cb,bot=True)
                if solid_:F.rect('conc',a,b,dp,z,z+1.05,cb);F.h('metal',a,b,dp,z+1.10,.05,.05,(.7,.7,.7))
                else:
                    for zz in(.1,1.05):F.h('metal',a,b,dp,z+zz,.04,.05,(.62,.62,.62))
                    for i in range(int((b-a)/.24)+1):F.v('metal',a+i*.24,dp,z+.1,z+1.05,.02,.02,(.62,.62,.62))
                for a_ in(a,b):F.side('conc',a_,0,dp,z,z+1.05,cb*.95)
                for i in range(1,int((b-a)/6.4)+1):F.side('conc',a+i*6.4,0,dp,z,z+2.2,cb*.97)
                n['bal']+=1;z+=fh
        if l>3 and r.random()<(.55 if use in('402','401','413') else .22):   # canopy over the door
            a=r.uniform(.3,max(.31,l-3.2));w=min(r.uniform(1.8,4.2),l-a-.2);c=TN[r.integers(5)];z=g+2.55
            if w>1.2 and split-g>2.4:F.flat('cloth',a,a+w,0,.02,z+.5,c);face('cloth',[F.P(a,.95,z),F.P(a+w,.95,z),F.P(a+w,0,z+.42),F.P(a,0,z+.42)],[(0,0)]*4,c);F.rect('cloth',a,a+w,.95,z-.2,z,np.array(c)*.9);[face('cloth',[F.P(x,0,z),F.P(x,.95,z),F.P(x,0,z+.42)],[(0,0)]*3,np.array(c)*.85) for x in(a,a+w)];n['can']+=1
        if l>3.2 and top-g>6 and r.random()<.30:             # projecting sign, a trade word
            k=int(r.integers(16));x=r.uniform(.5,l-.5);z=split+r.uniform(.2,.6);hh=min(2.1,top-z-.2)
            if hh>1.5:
                w=.35;box('metal',F.P(x,.14+w,0)[:2],F.n,F.d,w,.09,z,z+hh,(.8,.8,.8),bot=True)
                for sg in(-1,1):Q=[F.P(x+sg*.1,o,zz) for o,zz in((.16,z+.04),(.14+2*w-.02,z+.04),(.14+2*w-.02,z+hh-.04),(.16,z+hh-.04))];face('todayl',Q if sg<0 else [Q[1],Q[0],Q[3],Q[2]],[((u+.0)/16,v/16) for u,v in((k+.04,5.36),(k+.96,5.36),(k+.96,8.24),(k+.04,8.24))],W3)
                n['sign']+=1
        if l>4 and free(*(mid+nr*.9)):
            u=r.random();a=r.uniform(.8,l-.8)
            if u<.07:
                k=int(r.integers(3));c=F.P(a,.42,0)[:2];box('enamel',c,F.d,F.n,.5,.36,g,g+1.83,[(.85,.86,.88),(.66,.07,.08),(.06,.22,.50)][k]);face('todayl',[F.P(a+x,.79,zz) for x,zz in((-.49,g+.02),(.49,g+.02),(.49,g+1.81),(-.49,g+1.81))],[(x/16,y/16) for x,y in((2*k+.03,.03),(2*k+1.97,.03),(2*k+1.97,3.37),(2*k+.03,3.37))],W3);n['vend']+=1
            elif u<.32:
                for i in range(int(r.integers(1,4))):
                    c=F.P(a+i*.5,.35,0)[:2];gg=gz(*c);h=r.uniform(.22,.36);plan.tube(face,'conc',[(*c,gg),(*c,gg+h)],[.12,.17],[(.48,.30,.22),(.32,.32,.34),(.70,.68,.62)][r.integers(3)],9);leaves(*c,gg+h+.18,r.uniform(.18,.28),16,(.24,.37,.14),.8,.11);n['pot']+=1
            elif u<.42:
                for i in range(int(r.integers(1,4))):bike(F,a+i*.55,.95,gz(*F.P(a+i*.55,.95,0)[:2])+lift(*F.P(a+i*.55,.95,0)[:2]),[(.10,.14,.30),(.55,.56,.58),(.42,.08,.08),(.08,.08,.09)][r.integers(4)]);n['bike']+=1
    print('fronts',len(WF),n)
def bike(F,a,o,g,col):                                       # bicycle standing square to the wall
    P=lambda s,z:F.P(a,o+s,g+z)
    for c in(-.53,.53):
        R=[P(c+.33*math.cos(t),.33+.33*math.sin(t)) for t in np.linspace(0,2*math.pi,15)];[rod('wire',x,y,.020,.020,W3,4,False) for x,y in zip(R,R[1:])];[rod('metal',P(c-.31*math.cos(t),.33-.31*math.sin(t)),P(c+.31*math.cos(t),.33+.31*math.sin(t)),.004,.004,(.7,.7,.7),3,False) for t in np.arange(4)*.785]
    for x,y in(((-.53,.33),(-.05,.30)),((-.05,.30),(.36,.72)),((-.20,.78),(-.05,.30)),((-.18,.70),(.36,.80)),((-.53,.33),(-.18,.70)),((.53,.33),(.34,.98))):rod('metal',P(*x),P(*y),.017,.017,col,5,False)
    rod('wire',P(-.34,.86),P(-.10,.88),.055,.03,W3,6);rod('metal',F.P(a-.27,o+.28,g+1.02),F.P(a+.27,o+.28,g+1.02),.012,.012,(.7,.7,.7),5);box('metal',F.P(a,o+.62,0)[:2],F.d,F.n,.16,.12,g+.72,g+.94,(.6,.6,.6))
# ---------- people
def people(so,hh,gx,gy):
    from figures_now import CAST
    n=len(CAST);ME=[[round(float(v),4) for v in np.load(f'{H}/../data/figures_now/{i:02d}.npz')['meta']] for i in range(n)];by={}
    for i,c in enumerate(CAST):by.setdefault(c[0],[]).append(i)
    h_,w_=so.shape;blk=lambda x,y:bool(so[min(max(int((Y1-y)/(Y1-Y0)*h_),0),h_-1),min(max(int((x-X0)/(X1-X0)*w_),0),w_-1)]);PV=lambda x,y:.06 if inj(x,y) or inb(x,y) else lift(x,y);z=lambda x,y:gz(x,y)+PV(x,y);LP=[];tot=bad=0
    def street(P,o,v,cnt,kinds='vvvvvvvvk'):
        nonlocal tot,bad
        P=np.array(P,float);Q=[]
        for p,q in zip(P,P[1:]):m=max(1,int(np.hypot(*(q-p))/.5));Q+=[p+(q-p)*i/m for i in range(m)]
        Q=np.array(Q[4:-4]);T=np.gradient(Q,axis=0);T/=np.hypot(*T.T)[:,None];N=np.stack([-T[:,1],T[:,0]],1);S_=[]
        for sg in(1,-1):
            of=np.array([next((k for k in(o,o*.85,o*.7,o*.5,o*.25,0,-o*.3) if not any(blk(*(q+nn*(sg*k+e))) for e in(-.35,0,.35))),0.) for q,nn in zip(Q,N)]);of=np.array([of[max(i-4,0):i+5].min() for i in range(len(of))]);S_.append(Q+N*(sg*np.convolve(np.pad(of,4,'edge'),np.ones(9)/9,'valid'))[:,None])
        L=np.r_[S_[0],S_[1][::-1]]
        for _ in range(6):L=(np.roll(L,1,0)+L+np.roll(L,-1,0))/3
        for _ in range(4):
            for i,q in enumerate(L):
                if blk(*q):L[i]=next((q+np.array((math.cos(a),math.sin(a)))*r for r in np.arange(.3,3,.3) for a in np.arange(0,6.28,.4) if not blk(*(q+np.array((math.cos(a),math.sin(a)))*(r+.2)))),q)
            for _ in range(2):L=(np.roll(L,1,0)+2*L+np.roll(L,-1,0))/4
        L=L[::2];tot+=len(L);b=[i for i,q in enumerate(L) if blk(*q)];bad+=len(b);ln=float(np.hypot(*(np.roll(L,-1,0)-L).T).sum());s=np.sort(rl.uniform(0,ln,cnt));s=s[np.r_[True,np.diff(s)>2]]
        if b:print('  blocked',len(b),L[b[0]].round(1))
        LP.append(dict(p=[[round(float(a),2),round(float(c),2),round(z(a,c)+.02,2)] for a,c in L],v=v,w=[[int(rl.choice(by[kinds[rl.integers(len(kinds))]])),round(float(a),2)] for a in s],pro=0))
    W=plan.W;street([W(-38,0),W(224,0)],5.2,1.0,30);street([W(-158,-95),W(-158,105)],9.5,1.12,30);street([W(-128,-38.5),W(-98,-36.5),W(-76,-22),W(-62,-9.5),W(-42,-1)],3.6,1.0,8)
    for a in(0,87,174):street([W(a,9),W(a,165)],2.2,.95,9);street([W(a,-9),W(a,-150)],2.2,.95,8)
    street([(-143.6,-133.7),(-185.9,-162.5),(-216.4,-184.5),(-216.4,-203),(-210.5,-216.6),(-214.7,-233.5),(-221.5,-258.9),(-226,-280)],5.5,.95,14)
    street([J.P(0,10.3,0)[:2],J.P(0,2.0,0)[:2]],.8,.55,2,'k');street([b_(1.2,6.6),b_(16.2,6.5)],.5,.5,3,'kg' if 'g' in by else 'k');st=[]
    def stand(p,t,k):
        x,y=p
        if blk(x,y):print('  stand blocked',p);return
        st.append([int(rl.choice(by[k])),round(float(x),2),round(float(y),2),round(z(x,y)+.01,2),round(math.atan2(-(t[0]-x),t[1]-y)+rl.uniform(-.08,.08),3),0])
    S=b_;stand(S(9.1,7.3),S(9.4,10.5),'g');stand(S(10.0,7.2),S(9.4,10.5),'v');stand(S(15.3,6.4),S(15.05,3),'v');stand(J.P(.4,1.7,0)[:2],J.P(0,-4,0)[:2],'v');stand(J.P(-.5,1.9,0)[:2],J.P(0,-4,0)[:2],'g')
    def along(G,s):
        P=np.array(G['p']);D_=np.hypot(*(np.roll(P,-1,0)-P)[:,:2].T);c=np.r_[0,np.cumsum(D_)];s%=c[-1];i=min(int(np.searchsorted(c,s,'right')-1),len(P)-1);f=(s-c[i])/max(D_[i],1e-6);q=P[(i+1)%len(P)];d=P[(i+3)%len(P)]-P[i-1];return(*(P[i]+(q-P[i])*f),math.atan2(-d[0],d[1]))
    print('people',len(st),'standing',sum(len(G['w']) for G in LP),'walking, blocked path points',bad,'of',tot)
    return dict(tp=[[c[0],*m] for c,m in zip(CAST,ME)],st=st,loops=LP),[c[:5] for c in st]+[[t,*along(G,x),(x*1.7)%1,.84 if ME[t][4] else 1.] for G in LP for t,x in G['w']]
