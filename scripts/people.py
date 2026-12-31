"""Small period figures, all adults, all invented. Built facing +y, feet at the origin, metres."""
import math,numpy as np
SK=(.80,.58,.44);PALE=(.95,.86,.78);HR=(.025,.022,.022)
KM=[(.13,.16,.23),(.25,.25,.25),(.38,.27,.17),(.20,.26,.17),(.42,.36,.26),(.32,.17,.14),(.15,.14,.13),(.36,.36,.33)]
KW=[(.60,.18,.20),(.36,.22,.36),(.30,.42,.26),(.24,.36,.30),(.62,.26,.14),(.50,.26,.36),(.58,.44,.12),(.18,.24,.38)]      # clearly dyed, none near a skin tone
OB=[(.66,.52,.22),(.14,.13,.17),(.60,.16,.12),(.76,.70,.56),(.18,.32,.26)]
class B:
    def __init__(s):s.f=[]
    def add(s,m,p,c):s.f.append((m,[tuple(map(float,q)) for q in p],tuple(float(min(max(x,0),1)) for x in c)))
    def loft(s,R,m='folk',n=10,stripe=None):            # rings: z,rx,ry,cx,cy,colour
        P=[[(cx+rx*math.cos(i*2*math.pi/n),cy+ry*math.sin(i*2*math.pi/n),z) for i in range(n)] for z,rx,ry,cx,cy,c in R]
        for k in range(len(R)-1):
            for i in range(n):
                j=(i+1)%n;c=np.array(R[k][5])*(stripe if stripe and i%2 else 1);s.add(m,[P[k][i],P[k][j],P[k+1][j],P[k+1][i]],c)
        s.add(m,P[0][::-1],R[0][5]);s.add(m,P[-1],R[-1][5])
    def ball(s,x,y,z,a,b,c,col,m='folk',n=10,k=6):
        s.loft([(z+c*math.sin(t),max(a*math.cos(t),.002),max(b*math.cos(t),.002),x,y,col) for t in np.linspace(-1.5,1.5,k)],m,n)
    def rod(s,p,q,r,col,m='folk',n=5):
        p,q=np.array(p,float),np.array(q,float);t=(q-p)/np.linalg.norm(q-p);a=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0));a/=np.linalg.norm(a);b=np.cross(t,a);C=[[o+(a*math.cos(i*2*math.pi/n)+b*math.sin(i*2*math.pi/n))*r for i in range(n)] for o in(p,q)]
        for i in range(n):j=(i+1)%n;s.add(m,[C[0][i],C[1][i],C[1][j],C[0][j]],col)
        s.add(m,C[0],col);s.add(m,C[1][::-1],col)
    def slab(s,p,th,col,m='folk'):                      # polygon thickened along its normal
        p=[np.array(q,float) for q in p];n=np.cross(p[1]-p[0],p[2]-p[1]);n=n/np.linalg.norm(n)*th/2;A=[q-n for q in p];C=[q+n for q in p];s.add(m,A[::-1],col);s.add(m,C,col)
        for i in range(len(p)):j=(i+1)%len(p);s.add(m,[A[i],A[j],C[j],C[i]],col)
def hat(b,z,r,h,col):b.loft([(z,r,r,0,0,col),(z+h*.45,r*.72,r*.72,0,0,col),(z+h*.85,r*.3,r*.3,0,0,col),(z+h,.02,.02,0,0,col)],n=12)
def head(b,x,y,z,skin,hair,r):
    b.loft([(z-.17,.042,.045,x,y-.005,skin),(z-.08,.045,.05,x,y,skin)],n=7);b.ball(x,y,z,.074,.088,.112,skin);b.ball(x,y+.088,z-.012,.011,.016,.02,skin,n=5,k=4)
    for s in(-1,1):b.ball(x+s*.030,y+.077,z+.014,.012,.006,.005,HR,n=5,k=3)
    b.ball(x,y+.081,z-.052,.017,.006,.007,(.60,.16,.14) if hair!='man' else (.62,.36,.30),n=5,k=3)
    if hair=='man':                                     # shaved crown and topknot
        b.ball(x,y-.025,z+.012,.082,.082,.095,HR);b.ball(x,y+.018,z+.062,.058,.066,.052,(.60,.54,.48));b.rod((x,y-.085,z+.085),(x,y+.02,z+.128),.017,HR)
    elif hair in('woman','oiran'):
        k=1.0 if hair=='woman' else 1.4
        b.ball(x,y-.03,z+.06,.098*k,.095,.075,HR)
        for s in(-1,1):b.ball(x+s*.078*k,y-.012,z+.018,.042*k,.066,.056,HR)
        b.ball(x,y-.085,z+.115,.055*k,.062,.046*k,HR);b.ball(x,y-.125,z-.005,.052,.055,.052,HR);b.rod((x-.12*k,y-.06,z+.105),(x+.12*k,y-.06,z+.105),.008,(.78,.56,.24))
        if hair=='oiran':
            for i in range(4):
                for s in(-1,1):b.rod((x+s*.05,y-.02,z+.09+i*.012),(x+s*(.23-.012*i),y+.02,z+.055+i*.058),.006,(.85,.66,.28))
def sleeve(b,s,col,sh,hand,drop,w=.055,lin=(.75,.2,.16),y0=0):
    x0=s*.13;a=(x0,y0,sh);e=(hand[0]*.97,hand[1]*.92,hand[2]+.07);b.slab([a,e,(e[0]+s*.01,e[1],e[2]-drop),(x0+s*.055,y0+.3*hand[1],sh-.28-drop*.35)],w*1.7,col);b.slab([(e[0],e[1]+.004,e[2]+.004),(e[0]+s*.012,e[1]+.008,e[2]+.002),(e[0]+s*.02,e[1]+.008,e[2]-drop),(e[0]+s*.008,e[1],e[2]-drop)],w*1.5,lin);b.ball(hand[0],hand[1],hand[2]+.01,.028,.038,.036,SK,n=6,k=4)
def standing(r,kind='man',**o):
    b=B();fem=kind in('woman','shinzo','oiran');P=KW if fem else KM;c=np.array(o.get('col') or P[r.integers(8)])*r.uniform(.85,1.2);obi=np.array(OB[r.integers(5)]);st=.72 if r.random()<.45 and not fem else None;tall=o.get('tall',0);h=(1.52 if fem else 1.60)+r.uniform(-.04,.05)
    z=tall;sh=h-.27;geta=(.42,.30,.20)
    for s in(-1,1):b.slab([(s*.075-.045,-.11,z+.02),(s*.075+.045,-.11,z+.02),(s*.075+.045,.13,z+.02),(s*.075-.045,.13,z+.02)],.03 if not tall else .05,geta if not tall else (.03,.03,.03));b.ball(s*.075,.03,z+.06,.036,.10,.03,(.92,.90,.85) if kind!='shinzo' else SK,n=6,k=4)
    if tall:
        for s in(-1,1):b.slab([(s*.075-.04,-.05,0),(s*.075+.04,-.05,0),(s*.075+.04,-.05,z),(s*.075-.04,-.05,z)],.02,(.03,.03,.03));b.slab([(s*.075-.04,.07,0),(s*.075+.04,.07,0),(s*.075+.04,.07,z),(s*.075-.04,.07,z)],.02,(.03,.03,.03))
    big=kind=='oiran';hem=.30 if big else .20 if fem else .175
    if kind=='worker':                                  # tucked-up kimono, bare shins
        for s in(-1,1):b.loft([(.06,.034,.04,s*.08,s*.05,SK),(.40,.052,.056,s*.08,s*.03,SK),(.62,.07,.08,s*.07,0,(.12,.16,.28))],n=7)
        z0=.55
    else:z0=z+.05
    H=h+z;S=sh+z;w=S-.40
    if kind=='samurai':
        hk=np.array([(.20,.20,.24),(.28,.25,.20),(.16,.20,.22)][r.integers(3)]);b.loft([(z0,.25,.18,0,0,hk*.9),(z0+.45,.21,.155,0,0,hk),(w+.03,.15,.115,0,0,hk)],stripe=.82)
    else:b.loft([(z0,hem,hem*.86 if not big else .30,0,-.03 if fem else 0,(.62,.16,.14) if fem else c*.8),(z0+.05,hem*1.0,hem*.86 if not big else .30,0,-.03 if fem else 0,c*.92),(z0+(w-z0)*.55,.165,.135,0,0,c),(w,.148,.115,0,0,c)],stripe=st)
    ob=.17 if fem else .07;b.loft([(w-.03,.150,.120,0,0,obi),(w+ob,.150 if fem else .152,.122,0,0,obi)])
    b.loft([(w+ob,.150,.115,0,0,c),(S-.08,.178,.112,0,0,c),(S,.150,.09,0,-.01,c),(S+.06,.06,.055,0,-.01,c*1.05)],stripe=st)
    b.slab([(-.055,.085,S+.045),(0,.118,S-.13),(.0,.124,S-.13),(-.03,.09,S+.055)],.012,(.93,.90,.84));b.slab([(.055,.085,S+.045),(0,.118,S-.13),(-.0,.124,S-.13),(.03,.09,S+.055)],.012,(.93,.90,.84))
    if kind in('woman','shinzo'):b.slab([(-.12,-.15,w+.17),(.12,-.15,w+.17),(.10,-.17,w-.12),(-.10,-.17,w-.12)],.09,obi*1.05)
    if kind=='woman' and r.random()<.6:b.slab([(-.12,.135,w),(.12,.135,w),(.14,.165,z0+.18),(-.14,.165,z0+.18)],.012,(.14,.20,.38))
    if big:                                             # front-tied obi and quilted overrobe
        rb=np.array(o.get('robe',(.56,.06,.06)));b.slab([(-.20,.17,w+.24),(.20,.17,w+.24),(.24,.22,w-.45),(-.24,.22,w-.45)],.10,(.80,.62,.24));b.slab([(-.24,.18,w+.22),(.24,.18,w+.22),(.24,.20,w+.02),(-.24,.20,w+.02)],.13,(.86,.70,.32))
        for s in(-1,1):b.slab([(s*.10,.0,S+.02),(s*.25,-.02,S-.12),(s*.40,-.12,z+.10),(s*.17,.10,z+.10)],.09,rb)
        b.slab([(-.20,-.12,S),(.20,-.12,S),(.42,-.30,z+.08),(-.42,-.30,z+.08)],.10,rb);b.slab([(-.42,-.29,z+.10),(.42,-.29,z+.10),(.44,-.33,z+.0),(-.44,-.33,z+.0)],.14,(.12,.10,.18))
        for i in range(9):b.ball(r.uniform(-.26,.26),-.20-.13*(i/9)-.02,S-.25-i*.10,.055,.03,.055,[(.88,.72,.34),(.92,.88,.80),(.20,.36,.22)][i%3],n=7,k=4)
        c=rb
    if kind=='samurai' or (kind=='man' and r.random()<.5):  # haori
        hc=np.array(KM[r.integers(8)])*.8;b.loft([(w-.18,.205,.15,0,-.03,hc),(S-.10,.195,.128,0,-.02,hc),(S+.01,.155,.098,0,-.02,hc)])
        b.slab([(-.035,.125,S-.05),(.035,.125,S-.05),(.045,.135,w-.10),(-.045,.135,w-.10)],.012,obi);c=hc
    drop=.50 if kind in('shinzo','oiran') else .34 if fem else .25;arm=o.get('arm','down');R=(.27,.05,z+.80) if arm!='carry' else (.20,.27,z+1.02);Lh=(-.27,.05,z+.80) if arm=='down' else (-.20,.27,z+1.02)
    if arm=='pole':R=(.17,.30,z+1.05)
    if fem and arm=='down':R=(.09,.21,z+.93);Lh=(-.09,.21,z+.93)
    lin=(.70,.16,.14) if fem else (.55,.55,.52);sleeve(b,1,c,S-.02,R,drop,lin=lin);sleeve(b,-1,c,S-.02,Lh,drop,lin=lin)
    hz=H-.115;head(b,0,.012,hz,PALE if kind in('shinzo','oiran') else SK,'oiran' if big else 'woman' if fem else 'man',r)
    if kind=='samurai':
        for a,l in((0,.90),(.05,.55)):b.rod((-.13,.12-l*.22,w+.06+a),(-.21,.10-l*.92,w-.10+a),.016,(.06,.05,.06));b.rod((-.13,.12-l*.22,w+.06+a),(-.10,.17,w+.12+a),.017,(.55,.50,.42))
    p=o.get('prop')
    if p=='hat':hat(b,hz+.0,.27,.20,(.70,.58,.36))
    if p=='scarf':b.ball(0,-.012,hz+.022,.092,.092,.105,(.80,.82,.84));b.ball(0,.05,hz-.105,.06,.05,.03,(.80,.82,.84),n=7,k=4)
    if p=='bundle':b.ball(0,-.21,S-.10,.19,.13,.17,[(.16,.34,.24),(.30,.18,.38),(.46,.14,.12)][r.integers(3)]);b.rod((.10,.05,S+.02),(.03,-.12,S+.05),.022,(.2,.3,.25))
    if p=='tray':b.slab([(-.22,.22,1.06),(.22,.22,1.06),(.22,.46,1.06),(-.22,.46,1.06)],.03,(.42,.06,.04));[b.loft([(1.08,.035,.035,x,y,(.90,.88,.80)),(1.13,.045,.045,x,y,(.90,.88,.80))],n=8) for x,y in((-.1,.33),(.1,.36),(0,.28))]
    if p=='lantern':b.rod((.17,.26,z+1.05),(.20,.62,z+1.24),.011,(.12,.08,.06));lamp(b,.20,.62,z+1.0,.11,.17)
    if p=='pole':b.rod((.16,.30,z+.75),(.16,.34,z+2.25),.013,(.12,.08,.06));lamp(b,.16,.34,z+2.05,.17,.27)
    if p=='umbrella':
        b.rod((.0,.30,z+.95),(.0,1.0,z+2.55),.014,(.20,.10,.06));cx,cy,cz=0,1.02,z+2.42;n=20;q=[(cx+.95*math.cos(i*2*math.pi/n),cy+.95*math.sin(i*2*math.pi/n),cz-.12) for i in range(n)];q2=[(cx+.55*math.cos(i*2*math.pi/n),cy+.55*math.sin(i*2*math.pi/n),cz+.10) for i in range(n)]
        for i in range(n):j=(i+1)%n;k=1 if i%2 else .88;b.add('folk',[q[i],q[j],q2[j],q2[i]],(.52*k,.07*k,.06*k));b.add('folk',[q2[i],q2[j],(cx,cy,cz+.22)],(.84*k,.78*k,.64*k))
    if p=='yoke':
        b.rod((.13,-.85,S+.06),(.13,.85,S+.06),.02,(.62,.48,.28))
        for y in(-.78,.78):
            for a in(-.12,.12):b.rod((.13+a,y,S-.68),(.13,y,S+.05),.005,(.5,.42,.28),n=4)
            b.loft([(S-1.0,.17,.17,.13,y,(.70,.55,.36)),(S-.68,.20,.20,.13,y,(.74,.58,.38))],n=10);[b.ball(.13+r.uniform(-.1,.1),y+r.uniform(-.1,.1),S-.65,.06,.06,.05,o.get('goods',(.30,.44,.20)),n=6,k=4) for _ in range(5)]
    return b.f
def lamp(b,x,y,z,R,H):b.loft([(z-H,R*.55,R*.55,x,y,(1,.9,.8)),(z-H*.6,R*.92,R*.92,x,y,(1,.94,.86)),(z,R,R,x,y,(1,.95,.88)),(z+H*.6,R*.92,R*.92,x,y,(1,.94,.86)),(z+H,R*.55,R*.55,x,y,(1,.9,.8))],'lantern',9)
def seated(r,fem=True,bench=False):
    b=B();c=np.array((KW if fem else KM)[r.integers(8)])*r.uniform(.9,1.25);obi=OB[r.integers(5)];z=0
    if bench:
        z=.44;b.loft([(.06,.15,.12,0,.30,c*.85),(.40,.16,.13,0,.26,c)],n=8);b.slab([(-.17,-.10,z+.07),(.17,-.10,z+.07),(.15,.36,z+.05),(-.15,.36,z+.05)],.15,c)
        for s in(-1,1):b.ball(s*.07,.34,.05,.036,.09,.035,(.9,.88,.84),n=6,k=4)
    else:b.loft([(0,.26,.30,0,.02,c*.8),(.10,.25,.29,0,.03,c),(.20,.18,.20,0,0,c),(.26,.14,.13,0,-.05,c)])
    y=-.05 if not bench else 0;q=z+.22 if not bench else z+.08
    b.loft([(q,.145,.115,0,y,obi),(q+.15,.145,.115,0,y,obi)]);b.loft([(q+.15,.145,.11,0,y,c),(q+.40,.172,.108,0,y,c),(q+.47,.145,.088,0,y,c),(q+.52,.055,.05,0,y,c)])
    for s in(-1,1):sleeve(b,s,c,q+.44,(s*.10,.20+y,q+.14),.30 if fem else .2,lin=(.70,.16,.14) if fem else (.5,.5,.48),y0=y)
    b.slab([(-.05,y+.085,q+.50),(0,y+.118,q+.33),(.05,y+.085,q+.50)],.014,(.93,.90,.84));head(b,0,y+.012,q+.66,PALE if fem else SK,'woman' if fem else 'man',r)
    return b.f
VAR=[('man',{}),('man',dict(prop='scarf')),('samurai',{}),('samurai',dict(prop='hat')),('man',dict(prop='hat')),('man',dict(prop='bundle')),('worker',dict(prop='yoke',arm='down')),('worker',dict(prop='yoke',goods=(.78,.78,.80))),('woman',{}),('woman',dict(prop='tray',arm='carry')),('man',dict(prop='lantern',arm='pole')),('man',{}),('woman',dict(prop='bundle')),('worker',{})]
PRO=[('man',dict(prop='pole',arm='pole',col=(.14,.15,.18))),('shinzo',dict(col=(.62,.14,.18))),('oiran',dict(tall=.17)),('man',dict(prop='umbrella',arm='carry',col=(.14,.15,.18))),('shinzo',dict(col=(.18,.34,.36))),('woman',dict(col=(.14,.13,.17)))]
