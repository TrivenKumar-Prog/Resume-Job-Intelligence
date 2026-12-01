from pathlib import Path
from io import BytesIO
from fastapi import FastAPI,Depends,HTTPException,UploadFile,File,Request,Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field,EmailStr
from sqlalchemy.orm import Session
from pypdf import PdfReader
from .db import Base,engine,get_db
from .auth import User,LoginSession,current_user,hash_password,verify_password,issue_session,end_session
from .models import Resume,Job,Match
from .analyzer import extract_skills,match_resume_to_job
Base.metadata.create_all(bind=engine)
app=FastAPI(title="AI-Powered Resume & Job Intelligence",version="1.0.0")
STATIC=Path(__file__).resolve().parents[1]/"frontend"; app.mount("/static",StaticFiles(directory=STATIC),name="static")
class RegisterIn(BaseModel): name:str=Field(min_length=2,max_length=120); email:EmailStr; password:str=Field(min_length=8)
class LoginIn(BaseModel): email:EmailStr; password:str
class JobIn(BaseModel): title:str=Field(min_length=2,max_length=180); company:str=""; description:str=Field(min_length=20); required_skills:str=""
def own_resume(db,rid,uid):
 r=db.query(Resume).filter_by(id=rid,user_id=uid).first()
 if not r: raise HTTPException(404,"Resume not found")
 return r
def own_job(db,jid,uid):
 j=db.query(Job).filter_by(id=jid,user_id=uid).first()
 if not j: raise HTTPException(404,"Job not found")
 return j
@app.get("/api/health")
def health(): return {"status":"ok","analysis_mode":"transparent-keyword-baseline"}
@app.post("/api/auth/register")
def register(data:RegisterIn,response:Response,db:Session=Depends(get_db)):
 email=data.email.lower()
 if db.query(User).filter_by(email=email).first(): raise HTTPException(409,"Email already registered")
 u=User(name=data.name.strip(),email=email,password_hash=hash_password(data.password)); db.add(u); db.commit(); db.refresh(u); issue_session(u,response,db); return {"id":u.id,"name":u.name,"email":u.email}
@app.post("/api/auth/login")
def login(data:LoginIn,response:Response,db:Session=Depends(get_db)):
 u=db.query(User).filter_by(email=data.email.lower()).first()
 if not u or not verify_password(data.password,u.password_hash): raise HTTPException(401,"Invalid email or password")
 issue_session(u,response,db); return {"id":u.id,"name":u.name,"email":u.email}
@app.post("/api/auth/logout")
def logout(request:Request,response:Response,db:Session=Depends(get_db)):
 end_session(request,response,db); return {"message":"Logged out"}
@app.get("/api/auth/me")
def me(user:User=Depends(current_user)): return {"id":user.id,"name":user.name,"email":user.email}
@app.get("/api/dashboard")
def dashboard(user:User=Depends(current_user),db:Session=Depends(get_db)):
 return {"resumes":db.query(Resume).filter_by(user_id=user.id).count(),"jobs":db.query(Job).filter_by(user_id=user.id).count(),"analyses":db.query(Match).filter_by(user_id=user.id).count(),"average_match":round((sum(x.score for x in db.query(Match).filter_by(user_id=user.id).all())/db.query(Match).filter_by(user_id=user.id).count()),1) if db.query(Match).filter_by(user_id=user.id).count() else 0}
@app.post("/api/resumes")
async def upload_resume(file:UploadFile=File(...),user:User=Depends(current_user),db:Session=Depends(get_db)):
 filename=file.filename or "resume"; suffix=Path(filename).suffix.lower()
 if suffix not in {".pdf",".txt"}: raise HTTPException(400,"Only PDF and TXT files are supported")
 raw=await file.read()
 if len(raw)>5*1024*1024: raise HTTPException(413,"Maximum upload size is 5 MB")
 try: content="\n".join(p.extract_text() or "" for p in PdfReader(BytesIO(raw)).pages) if suffix==".pdf" else raw.decode("utf-8")
 except Exception: raise HTTPException(400,"Unable to read file. Please use a text-based PDF or TXT file")
 if not content.strip(): raise HTTPException(400,"No readable text found in this file")
 skills=extract_skills(content); r=Resume(user_id=user.id,filename=filename,extracted_text=content,skills=", ".join(skills)); db.add(r); db.commit(); db.refresh(r)
 return {"id":r.id,"filename":r.filename,"skills":skills,"created_at":r.created_at.isoformat()}
@app.get("/api/resumes")
def resumes(user:User=Depends(current_user),db:Session=Depends(get_db)):
 return [{"id":r.id,"filename":r.filename,"skills":r.skills.split(", ") if r.skills else [],"created_at":r.created_at.isoformat()} for r in db.query(Resume).filter_by(user_id=user.id).order_by(Resume.id.desc()).all()]
@app.get("/api/resumes/{rid}")
def resume_detail(rid:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
 r=own_resume(db,rid,user.id); return {"id":r.id,"filename":r.filename,"skills":r.skills.split(", ") if r.skills else [],"text":r.extracted_text,"created_at":r.created_at.isoformat()}
@app.delete("/api/resumes/{rid}")
def delete_resume(rid:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
 r=own_resume(db,rid,user.id); db.query(Match).filter_by(resume_id=rid,user_id=user.id).delete(); db.delete(r); db.commit(); return {"message":"Resume deleted"}
@app.post("/api/jobs")
def create_job(data:JobIn,user:User=Depends(current_user),db:Session=Depends(get_db)):
 j=Job(user_id=user.id,title=data.title,company=data.company,description=data.description,required_skills=data.required_skills); db.add(j); db.commit(); db.refresh(j); return {"id":j.id,"title":j.title,"company":j.company}
@app.get("/api/jobs")
def jobs(user:User=Depends(current_user),db:Session=Depends(get_db)):
 return [{"id":j.id,"title":j.title,"company":j.company,"required_skills":j.required_skills,"description":j.description} for j in db.query(Job).filter_by(user_id=user.id).order_by(Job.id.desc()).all()]
@app.get("/api/jobs/{jid}")
def job_detail(jid:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
 j=own_job(db,jid,user.id); return {"id":j.id,"title":j.title,"company":j.company,"description":j.description,"required_skills":j.required_skills}
@app.delete("/api/jobs/{jid}")
def delete_job(jid:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
 j=own_job(db,jid,user.id); db.query(Match).filter_by(job_id=jid,user_id=user.id).delete(); db.delete(j); db.commit(); return {"message":"Job deleted"}
@app.post("/api/matches")
def create_match(payload:dict,user:User=Depends(current_user),db:Session=Depends(get_db)):
 r=own_resume(db,int(payload.get("resume_id",0)),user.id); j=own_job(db,int(payload.get("job_id",0)),user.id)
 score,matched,missing,suggestions=match_resume_to_job(r.extracted_text,j.description,j.required_skills)
 m=Match(user_id=user.id,resume_id=r.id,job_id=j.id,score=score,matched_skills=", ".join(matched),missing_skills=", ".join(missing),recommendations="\n".join(suggestions)); db.add(m); db.commit(); db.refresh(m)
 return {"id":m.id,"score":score,"matched_skills":matched,"missing_skills":missing,"recommendations":suggestions,"disclaimer":"Transparent keyword matching baseline; not a hiring decision or semantic AI assessment."}
@app.get("/api/matches")
def matches(user:User=Depends(current_user),db:Session=Depends(get_db)):
 out=[]
 for m in db.query(Match).filter_by(user_id=user.id).order_by(Match.id.desc()).all():
  r=db.get(Resume,m.resume_id); j=db.get(Job,m.job_id); out.append({"id":m.id,"resume":r.filename if r else "Deleted","job":j.title if j else "Deleted","score":m.score,"matched_skills":m.matched_skills.split(", ") if m.matched_skills else [],"missing_skills":m.missing_skills.split(", ") if m.missing_skills else [],"recommendations":m.recommendations.split("\n") if m.recommendations else []})
 return out
@app.get("/api/matches/{mid}")
def match_detail(mid:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
 m=db.query(Match).filter_by(id=mid,user_id=user.id).first()
 if not m: raise HTTPException(404,"Analysis not found")
 r=db.get(Resume,m.resume_id); j=db.get(Job,m.job_id)
 return {"id":m.id,"resume":r.filename if r else "Deleted","job":j.title if j else "Deleted","score":m.score,"matched_skills":m.matched_skills.split(", ") if m.matched_skills else [],"missing_skills":m.missing_skills.split(", ") if m.missing_skills else [],"recommendations":m.recommendations.split("\n") if m.recommendations else []}
@app.get("/{path:path}")
def frontend(path:str=""):
 if path.startswith("api/"): raise HTTPException(404,"Not found")
 return FileResponse(STATIC/"index.html")
