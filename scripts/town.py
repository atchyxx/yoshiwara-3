"""Trades, street furniture and the crowd. Uses people.B solids in a frame: x to the right seen from the street, y out to the street."""
import math,numpy as np,people as pp
from people import B
WD=(.40,.27,.17);DW=(.20,.13,.09);STR=(.72,.60,.36)
TR=['soba','sushi','kashi','kusuri','hon','shichi','yu','sake','tabako','kami','tofu','komamono','kamiya','yasai','cha','ryori']
def tubb(b,x,y,z,r,h,c=(.70,.54,.34)):
    b.loft([(z,r*.9,r*.9,x,y,(.80,.66,.48)),(z+h,r,r,x,y,(.86,.70,.50))],'timber',n=14)
    for f in(.2,.72):b.loft([(z+h*f,r*(.915+.1*f),r*(.915+.1*f),x,y,(.30,.22,.12)),(z+h*(f+.07),r*(.922+.1*f),r*(.922+.1*f),x,y,(.30,.22,.12))],n=14)
def box(b,x,y,z,w,d,h,c):b.slab([(x-w/2,y-d/2,z+h/2),(x+w/2,y-d/2,z+h/2),(x+w/2,y+d/2,z+h/2),(x-w/2,y+d/2,z+h/2)],h,c)
def goods(k,w,r):
    """stock laid out on a shop floor w wide"""
    b=B();n=max(1,int(w/.55));X=[(-w/2)+w*(i+.5)/n for i in range(n)];g=TR[k]
    if g=='sake':
        for i,x in enumerate(X):
            for j in range(2 if r.random()<.6 else 1):tubb(b,x,-1.15,.0+j*.46,.23,.44,(.80,.70,.48))
        for x in X[::2]:tubb(b,x,-.4,0,.14,.2);b.rod((x,-.4,.2),(x,-.4,.36),.012,WD)
    elif g=='yasai':
        for x in X:
            tubb(b,x,-.4,0,.24,.14,STR);t=r.integers(3)
            for _ in range(6):
                a,c=x+r.uniform(-.14,.14),-.4+r.uniform(-.13,.13)
                if t==0:b.rod((a,c-.12,.17),(a,c+.12,.18),.032,(.92,.91,.84),n=6);b.ball(a,c-.17,.19,.05,.06,.04,(.16,.34,.10),n=6,k=4)
                elif t==1:b.ball(a,c,.18,.07,.07,.06,(.24,.42,.14),n=6,k=4)
                else:b.ball(a,c,.17,.05,.05,.05,(.28,.08,.20),n=6,k=4)
    elif g in('sushi','ryori','tofu'):
        for x in X:
            box(b,x,-.45,0,.46,.5,.10,(.36,.06,.04) if g!='tofu' else (.66,.52,.34))
            for i in range(3):
                for j in range(2):box(b,x-.14+.14*i,-.55+.2*j,.10,.10,.13,.05,(.93,.92,.88) if g=='tofu' else [(.92,.88,.80),(.80,.32,.22),(.86,.74,.36)][r.integers(3)])
        if g=='ryori':
            for x in X[::2]:tubb(b,x,-1.1,0,.27,.24);b.ball(x,-1.1,.25,.07,.22,.05,(.74,.24,.20),n=7,k=4)
    elif g in('hon','kamiya'):
        for x in X:
            for c in(-.35,-.8):
                h=0
                for i in range(int(r.integers(2,6))):box(b,x+r.uniform(-.02,.02),c,h,.30,.36,.045,[(.16,.24,.40),(.78,.72,.58),(.52,.20,.14),(.84,.80,.70),(.30,.42,.34)][r.integers(5)] if g=='hon' else (.90,.88,.80));h+=.05
        if g=='hon':
            for x in X:b.slab([(x-.13,-1.45,1.05),(x+.13,-1.45,1.05),(x+.13,-1.45,1.5),(x-.13,-1.45,1.5)],.01,[(.74,.62,.40),(.42,.52,.56),(.78,.48,.38)][r.integers(3)]);b.ball(x,-1.44,1.27,.06,.012,.14,[(.22,.26,.44),(.60,.20,.16)][r.integers(2)],n=7,k=5)
    elif g in('kusuri','kashi','tabako','cha','komamono'):
        for j in range(5):
            for x in X:box(b,x,-1.38,.05+j*.24,.50,.30,.21,WD);b.ball(x,-1.22,.16+j*.24,.02,.02,.02,(.08,.07,.06),n=5,k=3)
        for x in X:
            c={'kusuri':(.84,.80,.66),'kashi':(.86,.52,.48),'tabako':(.50,.32,.14),'cha':(.24,.34,.22),'komamono':(.60,.14,.12)}[g];box(b,x,-.42,0,.44,.42,.07,DW)
            for i in range(4):b.ball(x-.12+.24*(i%2),-.52+.2*(i//2),.10,.07,.07,.045,np.array(c)*r.uniform(.7,1.2),n=7,k=4)
    elif g=='soba':
        for x in X[::2]:
            box(b,x,-.55,.0,.6,.4,.26,(.36,.07,.05))
            for i in(-.15,.15):b.loft([(.26,.05,.05,x+i,-.55,(.22,.28,.40)),(.34,.09,.09,x+i,-.55,(.86,.86,.82))],n=9)
        for i in range(3):box(b,w/2-.35,-1.2,i*.09,.5,.5,.08,(.72,.55,.32))
    elif g=='kami':
        for x in X[::2]:box(b,x,-.8,0,.3,.3,.3,WD);b.loft([(.30,.10,.10,x,-.8,(.62,.50,.24)),(.38,.13,.13,x,-.8,(.62,.50,.24))],n=9)
    else:
        for x in X:box(b,x,-1.2,0,.45,.4,.5,DW);b.ball(x,-1.2,.58,.16,.12,.10,[(.20,.28,.42),(.55,.22,.18),(.3,.4,.3)][r.integers(3)],n=8,k=4)
    return b.f
def stall(r,k):
    """night stall carried on a pole: counter, shelf, little roof"""
    b=B();box(b,0,0,.35,1.7,.75,.07,WD);box(b,-.55,0,0,.5,.65,.36,DW);box(b,.55,0,0,.5,.65,.36,DW)
    for x in(-.8,.8):
        for y in(-.32,.32):b.rod((x,y,0),(x,y,1.95),.028,DW)
    box(b,0,-.18,.85,1.6,.36,.04,WD)
    for s in(-1,1):b.slab([(-.98,0,2.18),(.98,0,2.18),(.98,s*.62,1.92),(-.98,s*.62,1.92)],.035,(.46,.38,.30))
    for i in range(6):b.loft([(.89,.04,.04,-.6+i*.24,-.18,(.24,.30,.42)),(.96,.075,.075,-.6+i*.24,-.18,(.88,.87,.82))],n=8)
    for i in range(4):x0=-.78+i*.39;b.slab([(x0+.01,.34,1.86),(x0+.38,.34,1.86),(x0+.38,.36,1.52),(x0+.01,.36,1.52)],.012,[(.05,.08,.20),(.36,.09,.05)][k%2])
    pp.lamp(b,.92,.42,1.6,.12,.20);return b.f
def kago():                                              # wicker litter hung from a pole, reed blinds at the sides
    b=B();b.rod((0,-1.9,1.35),(0,1.9,1.35),.042,(.62,.48,.34),'timber',n=8);b.slab([(-.36,-.55,.13),(.36,-.55,.13),(.36,.55,.13),(-.36,.55,.13)],.05,(.60,.48,.36),'timber')
    for y in(-.5,.5):
        for x in(-.34,.34):b.rod((x,y,.14),(x*.5,y*.9,1.33),.020,(.60,.50,.30),'bamboo',n=7)
    RB=(.46,.36,.20)
    for s in(-1,1):
        P=lambda y,t:(s*(.36-.16*t),y*(1-.08*t),.15+1.09*t);b.slab([P(-.54,.74),P(.54,.74),P(.54,1),P(-.54,1)],.02,RB,'bamboo')
        for k in range(5):b.rod(P(-.54,.75+.055*k),P(.54,.75+.055*k),.008,(.25,.18,.10),n=5)
        for t in(.0,.16,.32):b.rod(P(-.52,t),P(.52,t),.013,(.52,.42,.24),'bamboo',n=6)
    b.slab([(-.35,-.53,.15),(.35,-.53,.15),(.21,-.49,1.24),(-.21,-.49,1.24)],.025,RB,'bamboo')
    for k in range(12):t=k/11;b.rod((-.35+.14*t,-.545+.04*t,.17+1.05*t),(.35-.14*t,-.545+.04*t,.17+1.05*t),.009,(.28,.20,.11) if k%3 else (.60,.48,.28),n=5)
    b.slab([(-.29,-.42,.21),(.29,-.42,.21),(.29,.45,.21),(-.29,.45,.21)],.09,(.30,.07,.06),'cloth');b.rod((0,.30,1.30),(0,.30,.86),.010,(.75,.70,.58),n=5);return b.f
def cart(r):
    b=B();b.slab([(-.475,-1.25,.655),(.475,-1.25,.655),(.475,1.25,.655),(-.475,1.25,.655)],.07,(.62,.50,.38),'timber')
    for x in(-.45,.45):b.rod((x,1.2,.65),(x*.8,2.4,.75),.03,WD)
    for s in(-1,1):
        q=[(s*.58,.52*math.cos(t),.55+.52*math.sin(t)) for t in np.linspace(0,2*math.pi,17)]
        for u,v in zip(q,q[1:]):b.rod(u,v,.045,DW,n=4)
        for i in range(0,16,2):b.rod((s*.58,0,.55),q[i],.022,WD,n=4)
    b.rod((-.62,0,.55),(.62,0,.55),.04,DW)
    for i in range(5):tubb(b,-.22+.44*(i%2),-.85+.55*(i//2),.69,.22,.42,(.80,.70,.48))
    return b.f
def templates(M,face):
    """every figure once, at the origin; keys pNN@material"""
    T=[];r=np.random.default_rng(1789)
    def add(kind,f):
        n=f'p{len(T):02d}';T.append(kind)
        for m,p,c in f:
            if m=='folk':c=np.array(c);g=c.mean();c=tuple(float(x) for x in np.clip((g+(c-g)*.80)**1.45*(1.04,1.0,.90),0,1))      # dyed cloth is duller than the picked values
            b=M.setdefault(n+'@'+m,dict(v=[],u=[],c=[],n=[]));b['v']+=p;b['u']+=[(0,0)]*len(p);b['c']+=[(*c,1)]*len(p);b['n'].append(len(p))
    for i in list(range(len(pp.VAR)))+[0,0,1,3,5,8,11,12]:k,o=pp.VAR[i];add('lamp' if o.get('prop')=='lantern' else 'yoke' if o.get('prop')=='yoke' else 'maid' if o.get('prop')=='tray' else 'w' if k=='woman' else 'm',pp.standing(r,k,**o))
    for k,o in pp.PRO:add('pro',pp.standing(r,k,**o))
    for _ in range(6):add('sit',pp.seated(r,True))
    for _ in range(3):add('bench',pp.seated(r,False,True))
    add('benchw',pp.seated(r,True,True))
    for _ in range(3):add('keep',pp.seated(r,False))
    return T
