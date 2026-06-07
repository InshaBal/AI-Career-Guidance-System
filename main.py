import os
import json
import logging
import datetime
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from jose import jwt

# Local imports
from database import init_db, get_db, User, hash_password, verify_password
import ml_engine

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# JWT Configuration
SECRET_KEY = "career_guidance_system_super_secret_jwt_key_2026"
ALGORITHM = "HS256"

def create_access_token(username: str) -> str:
    return jwt.encode({"sub": username}, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_412_PRECONDITION_FAILED,
            detail="Authorization token missing or invalid format"
        )
    token = authorization.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token credentials")
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")
        
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user

# Initialize App & DB
init_db()
app = FastAPI(title="AI Career Guidance & Resume Analyzer API")

# Add CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------- AUTH ROUTES -----------------

@app.post("/api/auth/signup")
def signup(payload: dict, db: Session = Depends(get_db)):
    username = payload.get("username")
    email = payload.get("email")
    password = payload.get("password")
    
    if not username or not email or not password:
        raise HTTPException(status_code=400, detail="Username, email and password are required")
        
    # Check duplicate
    existing_user = db.query(User).filter((User.username == username) | (User.email == email)).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username or email already registered")
        
    hashed_pwd = hash_password(password)
    user = User(username=username, email=email, hashed_password=hashed_pwd)
    db.add(user)
    db.commit()
    return {"message": "User registered successfully"}

@app.post("/api/auth/login")
def login(payload: dict, db: Session = Depends(get_db)):
    username = payload.get("username")
    password = payload.get("password")
    
    if not username or not password:
        raise HTTPException(status_code=400, detail="Username and password are required")
        
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
        
    token = create_access_token(username)
    return {
        "access_token": token,
        "token_type": "bearer",
        "username": user.username,
        "email": user.email,
        "has_resume": user.resume_text is not None,
        "career_interest": user.career_interest
    }

# ----------------- RESUME ROUTES -----------------

@app.post("/api/resume/upload")
async def upload_resume(
    file: UploadFile = File(...), 
    x_gemini_key: Optional[str] = Header(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check extension
    filename = file.filename.lower()
    if not (filename.endswith(".pdf") or filename.endswith(".docx")):
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are allowed")
        
    file_bytes = await file.read()
    
    # Extract Text
    text = ""
    if filename.endswith(".pdf"):
        text = ml_engine.extract_text_from_pdf(file_bytes)
    elif filename.endswith(".docx"):
        text = ml_engine.extract_text_from_docx(file_bytes)
        
    if not text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from the uploaded file. Ensure it is not an image.")
        
    # Parse resume
    if x_gemini_key and x_gemini_key.strip():
        logger.info("Using Gemini API for parsing")
        parsed_data = ml_engine.gemini_parse(text, x_gemini_key.strip())
    else:
        logger.info("Using heuristics engine for parsing")
        parsed_data = ml_engine.heuristics_parse(text)
        
    # Save to user database
    current_user.resume_text = text
    current_user.parsed_profile = json.dumps(parsed_data)
    db.commit()
    
    # Sync to CSV
    try:
        gap = {"matching": [], "missing": []}
        ml_engine.sync_user_to_csv(current_user.username, current_user.email, current_user.career_interest, None, None, parsed_data.get("skills", []), gap)
    except Exception as e:
        logger.error(f"Post-upload CSV sync failed: {e}")
        
    return parsed_data

@app.get("/api/resume/profile")
def get_profile(current_user: User = Depends(get_current_user)):
    if not current_user.parsed_profile:
        raise HTTPException(status_code=404, detail="No profile found. Please upload a resume first.")
    return json.loads(current_user.parsed_profile)

@app.post("/api/resume/profile/update")
def update_profile(
    profile_data: dict, 
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not current_user.parsed_profile:
        raise HTTPException(status_code=400, detail="No existing profile. Please upload a resume first.")
        
    # Merge or overwrite
    current_user.parsed_profile = json.dumps(profile_data)
    db.commit()
    
    # Sync to CSV
    try:
        gap = {"matching": [], "missing": []}
        if current_user.career_interest:
            gap = ml_engine.compute_skill_gap(profile_data.get("skills", []), current_user.career_interest)
        ml_engine.sync_user_to_csv(current_user.username, current_user.email, current_user.career_interest, None, None, profile_data.get("skills", []), gap)
    except Exception as e:
        logger.error(f"Post-update CSV sync failed: {e}")
        
    return {"message": "Profile updated successfully", "profile": profile_data}

# ----------------- ANALYSIS & METRICS -----------------

@app.post("/api/resume/analyze")
def analyze_resume(
    payload: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    career = payload.get("career")
    if not career:
        raise HTTPException(status_code=400, detail="Career field selection is required")
        
    if not current_user.parsed_profile or not current_user.resume_text:
        raise HTTPException(status_code=400, detail="Please upload a resume before starting analysis")
        
    # Save Career Selection
    current_user.career_interest = career
    db.commit()
    
    profile = json.loads(current_user.parsed_profile)
    text = current_user.resume_text
    
    # Run Calculations
    ats_score, ats_breakdown = ml_engine.calculate_ats_score(profile, text)
    suggestions = ml_engine.generate_suggestions(profile, text, career)
    skill_gap = ml_engine.compute_skill_gap(profile.get("skills", []), career)
    readiness = ml_engine.calculate_career_readiness(profile, text, career)
    roadmap = ml_engine.generate_personalized_roadmap(profile.get("skills", []), career)
    salaries = ml_engine.predict_salaries(readiness["readiness_score"], career)
    
    # 1. Job Matches (Matching & Missing skills detail list per role)
    job_matches = ml_engine.calculate_job_matches(profile.get("skills", []), career)
    
    # 2. Sync to CSV
    try:
        interview_data = profile.get("interview")
        ml_engine.sync_user_to_csv(
            current_user.username, 
            current_user.email, 
            career, 
            ats_score, 
            readiness["readiness_score"], 
            profile.get("skills", []), 
            skill_gap, 
            interview_data
        )
    except Exception as e:
        logger.error(f"Post-analyze CSV sync failed: {e}")
        
    # Jobs list matching career
    jobs = ml_engine.CAREER_DATA[career]["roles"]
    
    return {
        "ats_score": ats_score,
        "ats_breakdown": ats_breakdown,
        "suggestions": suggestions,
        "skill_gap": skill_gap,
        "readiness_scores": readiness,
        "roadmap": roadmap,
        "jobs": jobs,
        "salaries": salaries,
        "job_matches": job_matches
    }

# ----------------- CHATBOT ROUTE -----------------

@app.post("/api/chat")
def chatbot_interaction(
    payload: dict,
    x_gemini_key: Optional[str] = Header(None),
    current_user: User = Depends(get_current_user)
):
    message = payload.get("message")
    if not message:
        raise HTTPException(status_code=400, detail="Message is required")
        
    # Load user details for context
    profile = {}
    if current_user.parsed_profile:
        profile = json.loads(current_user.parsed_profile)
    career = current_user.career_interest or "Software Engineering"
    
    if x_gemini_key and x_gemini_key.strip():
        logger.info("Chatting using live Gemini API")
        reply = ml_engine.gemini_chat_response(message, profile, career, x_gemini_key.strip())
    else:
        logger.info("Chatting using local rule-based advisor")
        reply = ml_engine.local_chat_response(message, profile, career)
        
    return {"reply": reply}

# ----------------- MOCK INTERVIEW ROUTES -----------------

@app.post("/api/interview/start")
def start_interview(
    payload: dict,
    current_user: User = Depends(get_current_user)
):
    role = payload.get("role")
    if not role:
        raise HTTPException(status_code=400, detail="Interview role is required")
        
    questions = ml_engine.get_interview_questions(role)
    return {
        "role": role,
        "questions": questions
    }

@app.post("/api/interview/evaluate")
def evaluate_interview(
    payload: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    role = payload.get("role")
    questions = payload.get("questions")
    answers = payload.get("answers")
    
    if not role or not questions or not answers:
        raise HTTPException(status_code=400, detail="Role, questions, and answers are required")
        
    if not current_user.parsed_profile:
        raise HTTPException(status_code=400, detail="Please upload a resume first")
        
    # Evaluate answers
    evaluation = ml_engine.evaluate_interview_answers(role, questions, answers)
    
    # Store interview results in profile
    profile = json.loads(current_user.parsed_profile)
    interview_data = {
        "role": role,
        "overall_score": evaluation["overall_score"],
        "technical_score": evaluation["technical_score"],
        "communication_score": evaluation["communication_score"],
        "confidence_score": evaluation["confidence_score"],
        "suggestions": evaluation["suggestions"],
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    profile["interview"] = interview_data
    current_user.parsed_profile = json.dumps(profile)
    db.commit()
    
    # Trigger CSV sync with updated interview details
    ats_score = None
    readiness_score = None
    skill_gap = {"matching": [], "missing": []}
    
    if current_user.resume_text:
        ats_score, _ = ml_engine.calculate_ats_score(profile, current_user.resume_text)
    if current_user.career_interest:
        readiness = ml_engine.calculate_career_readiness(profile, current_user.resume_text or "", current_user.career_interest)
        readiness_score = readiness["readiness_score"]
        skill_gap = ml_engine.compute_skill_gap(profile.get("skills", []), current_user.career_interest)
        
    try:
        ml_engine.sync_user_to_csv(
            current_user.username, 
            current_user.email, 
            current_user.career_interest, 
            ats_score, 
            readiness_score, 
            profile.get("skills", []), 
            skill_gap, 
            interview_data
        )
    except Exception as e:
        logger.error(f"Post-interview CSV sync failed: {e}")
        
    return evaluation

# Create static files directory if not exists
os.makedirs("static", exist_ok=True)

# Mount Frontend static files
app.mount("/", StaticFiles(directory="static", html=True), name="static")
