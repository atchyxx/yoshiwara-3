import math
LON0,LON1,LAT0,LAT1=139.7885,139.8030,35.7190,35.7300
OLON,OLAT=139.7955,35.7242            # local origin (Senzoku 4-chome)
_a=6378137.0;_e2=0.00669438002290
_s=math.sin(math.radians(OLAT));_w=math.sqrt(1-_e2*_s*_s)
MX=math.radians(1)*_a/_w*math.cos(math.radians(OLAT))      # m per deg lon
MY=math.radians(1)*_a*(1-_e2)/_w**3                        # m per deg lat
def xy(lat,lon): return ((lon-OLON)*MX,(lat-OLAT)*MY)
def tile(lat,lon,z):
    n=2**z;r=math.radians(lat)
    return ((lon+180)/360*n,(1-math.asinh(math.tan(r))/math.pi)/2*n)
