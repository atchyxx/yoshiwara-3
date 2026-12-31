import sys,os,urllib.request
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from conf import *
from concurrent.futures import ThreadPoolExecutor
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data')
jobs=[]
for z,name,ext,d in((18,'seamlessphoto','jpg','photo'),(15,'dem5a_png','png','dem')):
    x0,y0=tile(LAT1,LON0,z);x1,y1=tile(LAT0,LON1,z)
    for x in range(int(x0),int(x1)+1):
        for y in range(int(y0),int(y1)+1): jobs.append((f'https://cyberjapandata.gsi.go.jp/xyz/{name}/{z}/{x}/{y}.{ext}',f'{R}/{d}/{z}_{x}_{y}.{ext}'))
def get(j):
    if os.path.exists(j[1]): return 0
    b=urllib.request.urlopen(j[0],timeout=30).read();open(j[1],'wb').write(b);return len(b)
with ThreadPoolExecutor(6) as ex: r=list(ex.map(get,jobs))
print('tiles',len(r),'bytes',sum(r))
