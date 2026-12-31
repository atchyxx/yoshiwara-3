import sys,re,json,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from conf import *
src,kind,out=sys.argv[1:4]
s=open(src,encoding='utf8').read()
g=lambda p,b:(lambda m:m.group(1) if m else None)(re.search(p,b))
def rings(b):
    res=[]
    for poly in re.findall(r'<gml:Polygon.*?</gml:Polygon>',b,re.S):
        R=[]
        for pl in re.findall(r'<gml:posList[^>]*>([^<]*)<',poly):
            v=list(map(float,pl.split()));R.append([(*xy(v[i],v[i+1]),v[i+2]) for i in range(0,len(v)-3,3)])
        res.append(R)
    return res
X0,Y0=xy(LAT0,LON0);X1,Y1=xy(LAT1,LON1)
inside=lambda r:any(X0<=p[0]<=X1 and Y0<=p[1]<=Y1 for p in r)
o=[]
if kind=='bldg':
    for b in re.findall(r'<bldg:Building .*?</bldg:Building>',s,re.S):
        fp=g(r'(?s)<bldg:lod0(?:FootPrint|RoofEdge)>(.*?)</bldg:lod0',b);l1=g(r'(?s)<bldg:lod1Solid>(.*?)</bldg:lod1Solid>',b)
        if not fp or not l1: continue
        z=[p[2] for poly in rings(l1) for r in poly for p in r]
        for poly in rings(fp):
            if not inside(poly[0]): continue
            o.append(dict(id=g(r'gml:id="([^"]+)',b),cho=g(r'町丁目名称"><gen:value>([^<]*)',b),ku=g(r'区名"><gen:value>([^<]*)',b),
              use=g(r'<bldg:usage[^>]*>(\d+)',b),st=int(g(r'<bldg:storeysAboveGround>(\d+)',b) or 9999),stc=g(r'<uro:buildingStructureType[^>]*>(\d+)',b),
              z0=min(z),z1=max(z),rings=[[[round(p[0],3),round(p[1],3)] for p in r] for r in poly]))
else:
    for b in re.findall(r'<tran:Road .*?</tran:Road>',s,re.S):
        for poly in rings(b):
            if inside(poly[0]): o.append(dict(f=g(r'<tran:function[^>]*>(\d+)',b),w=g(r'<uro:width[^>]*>([\d.]+)',b),rings=[[[round(p[0],3),round(p[1],3)] for p in r] for r in poly]))
json.dump(o,open(out,'w'),ensure_ascii=False);print(os.path.basename(src),len(o))
