from sqlalchemy import Column,Integer,String,Text,DateTime,Float,ForeignKey
from datetime import datetime
from .db import Base
class Resume(Base):
 __tablename__="resumes"
 id=Column(Integer,primary_key=True,index=True); user_id=Column(Integer,ForeignKey("users.id"),index=True,nullable=False)
 filename=Column(String(255),nullable=False); extracted_text=Column(Text,nullable=False); skills=Column(Text,default=""); created_at=Column(DateTime,default=datetime.utcnow)
class Job(Base):
 __tablename__="jobs"
 id=Column(Integer,primary_key=True,index=True); user_id=Column(Integer,ForeignKey("users.id"),index=True,nullable=False)
 title=Column(String(180),nullable=False); company=Column(String(180),default=""); description=Column(Text,nullable=False); required_skills=Column(Text,default=""); created_at=Column(DateTime,default=datetime.utcnow)
class Match(Base):
 __tablename__="matches"
 id=Column(Integer,primary_key=True,index=True); user_id=Column(Integer,ForeignKey("users.id"),index=True,nullable=False)
 resume_id=Column(Integer,ForeignKey("resumes.id"),nullable=False); job_id=Column(Integer,ForeignKey("jobs.id"),nullable=False)
 score=Column(Float,default=0); matched_skills=Column(Text,default=""); missing_skills=Column(Text,default=""); recommendations=Column(Text,default=""); created_at=Column(DateTime,default=datetime.utcnow)
