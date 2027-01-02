"""Sidewalks, carriageways and crossings from PLATEAU LOD2 (tran:TrafficArea) -> data/traffic.json. Plain Python is enough."""
import re,json,os,sys
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from conf import xy
BOX=(-345,-335,275,275);o=[]                 # the old quarter, the shrine, the Benten site and the Mikaeri crossing
for k in('53394663','53394664','53394673','53394674'):
    s=open(f'{H}/../data/gml/{k}_tran.gml',encoding='utf8').read()
    for t in('TrafficArea','AuxiliaryTrafficArea'):
        for b in re.findall(rf'<tran:{t} .*?</tran:{t}>',s,re.S):
            f=re.search(r'function[^>]*>(\d+)',b).group(1)
            for poly in re.findall(r'<gml:Polygon.*?</gml:Polygon>',b,re.S):
                R=[]
                for pl in re.findall(r'<gml:posList[^>]*>([^<]*)<',poly):v=list(map(float,pl.split()));R.append([[round(c,3) for c in xy(v[i],v[i+1])] for i in range(0,len(v)-3,3)])
                if R and any(BOX[0]<p[0]<BOX[2] and BOX[1]<p[1]<BOX[3] for p in R[0]):o.append(dict(f=int(f),r=R))
json.dump(o,open(H+'/../data/traffic.json','w'));print(len(o),{f:sum(q['f']==f for q in o) for f in(1000,1020,2000,3000)})
