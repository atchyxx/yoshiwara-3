"""Label positions of today's chome: median of PLATEAU buildings (by town code) inside the model. Prints rows for NOWL in web/main.js."""
import os,re,sys,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from conf import *
T={'13106018':'千束','13106022':'日本堤','13106034':'竜泉','13106002':'浅草','13106026':'東浅草','13106012':'清川','13106005':'今戸'};N=' 一二三四五六七';X0,Y0=xy(LAT0,LON0);X1,Y1=xy(LAT1,LON1);P={}
for f in glob.glob(os.path.dirname(os.path.abspath(__file__))+'/../data/gml/*_bldg.gml'):
    c=None;w=False
    for l in open(f,encoding='utf8'):
        if '<bldg:Building ' in l:c=None
        elif '13+区市町村コード' in l:w=True
        elif w and '<gen:value>' in l:c=re.search('>([^<]*)<',l)[1];w=False
        elif c and '<gml:posList>' in l:
            v=l.split('>')[1].split('<')[0].split()[:2];x,y=xy(float(v[0]),float(v[1]));c_=c;c=None
            if X0<x<X1 and Y0<y<Y1:P.setdefault(c_,[]).append((x,y))
print('bounds',X0,Y0,X1,Y1)
for c,p in sorted(P.items()):
    if c[:8] in T and len(p)>=60:print([round(sorted(q[i] for q in p)[len(p)//2]) for i in(0,1)],T[c[:8]]+N[int(c[-3:])]+'丁目',len(p))
