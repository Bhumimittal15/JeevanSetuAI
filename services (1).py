import math
from .models import Resource
SEV={"LOW":25,"MEDIUM":50,"HIGH":75,"CRITICAL":100}
def distance_km(a,b,c,d):
 p1=math.radians(a); p2=math.radians(c); dp=math.radians(c-a); dl=math.radians(d-b)
 x=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
 return 6371*2*math.asin(math.sqrt(x))
def priority_score(severity):
 score=float(SEV.get(severity.upper(),50)); level="CRITICAL" if score>=80 else "HIGH" if score>=60 else "MEDIUM" if score>=40 else "LOW"
 return score,level
def choose_resource(db,lat,lon):
 r=db.query(Resource).filter(Resource.status=="AVAILABLE").all()
 return min(r,key=lambda x:distance_km(lat,lon,x.latitude,x.longitude)) if r else None
