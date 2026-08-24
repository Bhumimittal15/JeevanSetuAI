from datetime import datetime
from sqlalchemy import Column,Integer,String,Float,DateTime,ForeignKey,Boolean
from .database import Base
class Disaster(Base):
 __tablename__="disasters"; id=Column(Integer,primary_key=True); name=Column(String,nullable=False); disaster_type=Column(String,nullable=False); severity=Column(String,default="HIGH"); latitude=Column(Float,nullable=False); longitude=Column(Float,nullable=False); status=Column(String,default="ACTIVE"); created_at=Column(DateTime,default=datetime.utcnow)
class Survivor(Base):
 __tablename__="survivors"; id=Column(Integer,primary_key=True); disaster_id=Column(Integer,ForeignKey("disasters.id"),nullable=False); latitude=Column(Float,nullable=False); longitude=Column(Float,nullable=False); confidence=Column(Float,default=0); severity=Column(String,default="MEDIUM"); priority_score=Column(Float,default=0); priority_level=Column(String,default="MEDIUM"); status=Column(String,default="DETECTED"); detected_at=Column(DateTime,default=datetime.utcnow)
class Hazard(Base):
 __tablename__="hazards"; id=Column(Integer,primary_key=True); disaster_id=Column(Integer,ForeignKey("disasters.id"),nullable=False); hazard_type=Column(String,nullable=False); latitude=Column(Float,nullable=False); longitude=Column(Float,nullable=False); severity=Column(String,default="MEDIUM"); confidence=Column(Float,default=0); status=Column(String,default="ACTIVE"); detected_at=Column(DateTime,default=datetime.utcnow)
class Resource(Base):
 __tablename__="resources"; id=Column(Integer,primary_key=True); name=Column(String,unique=True,nullable=False); resource_type=Column(String,nullable=False); latitude=Column(Float,nullable=False); longitude=Column(Float,nullable=False); status=Column(String,default="AVAILABLE"); capability=Column(String,default="GENERAL"); battery=Column(Float,default=100)
class Mission(Base):
 __tablename__="missions"; id=Column(Integer,primary_key=True); disaster_id=Column(Integer,ForeignKey("disasters.id"),nullable=False); survivor_id=Column(Integer,ForeignKey("survivors.id"),nullable=False); resource_id=Column(Integer,ForeignKey("resources.id")); priority_score=Column(Float,default=0); status=Column(String,default="ASSIGNED"); created_at=Column(DateTime,default=datetime.utcnow); updated_at=Column(DateTime,default=datetime.utcnow)
class Alert(Base):
 __tablename__="alerts"; id=Column(Integer,primary_key=True); disaster_id=Column(Integer,ForeignKey("disasters.id"),nullable=False); alert_type=Column(String,nullable=False); severity=Column(String,default="INFO"); message=Column(String,nullable=False); read=Column(Boolean,default=False); created_at=Column(DateTime,default=datetime.utcnow)
