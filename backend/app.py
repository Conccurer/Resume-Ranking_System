from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Header, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from inference.pipeline import rank_resume, rank_resume_debug
from utils.pdf_reader import extract_text_from_pdf, PDFExtractionError
from db.database import init_db, get_connection
from services.application_tasks import update_application_ranks
from inference.preprocessing import clean_job_description, clean_resume
from fastapi.middleware.cors import CORSMiddleware
from auth.auth import (
    hash_password, verify_password, create_access_token, verify_token
)
from pydantic import BaseModel
import json
import os
import uuid
from typing import Optional
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

app = FastAPI(title="Resume Ranking System")

# Serve uploaded files (JDs and resumes) at /uploads/*
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

def parse_cors_origins():
    raw_origins = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173",
    )
    return [origin.strip() for origin in raw_origins.split(",") if origin.strip()]


app.add_middleware(
    CORSMiddleware,
    allow_origins=parse_cors_origins(),
    allow_credentials=os.getenv("CORS_ALLOW_CREDENTIALS", "true").lower() == "true",
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()


def load_or_build_explanation(row, conn):
    explanation_json = row["explanation_json"] if "explanation_json" in row.keys() else None
    if explanation_json:
        try:
            return json.loads(explanation_json)
        except json.JSONDecodeError:
            pass

    explanation = rank_resume(row["jd_text"], row["resume_text"])
    conn.execute(
        "UPDATE applications SET explanation_json = ? WHERE id = ?",
        (json.dumps(explanation), row["application_id"]),
    )
    conn.commit()
    return explanation


def validate_pdf_upload(file: UploadFile, label: str):
    filename = (file.filename or "").lower()
    if not filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail=f"{label} must be a PDF file.")


def extract_pdf_text_or_raise(file_bytes: bytes, label: str):
    try:
        return extract_text_from_pdf(file_bytes)
    except PDFExtractionError as exc:
        raise HTTPException(status_code=422, detail=f"{label}: {exc}") from exc


# ==================== Pydantic Models ====================

class StudentRegister(BaseModel):
    name: str
    enrollment_no: str
    college_name: str
    email: str
    password: str

class StudentLogin(BaseModel):
    email: str
    password: str

class RecruiterRegister(BaseModel):
    name: str
    company_name: str
    email: str
    password: str

class RecruiterLogin(BaseModel):
    email: str
    password: str

# ==================== Dependency for Auth ====================

async def get_current_user(authorization: Optional[str] = Header(None)):
    """Extract and verify JWT token"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing token")
    
    try:
        scheme, token = authorization.split(" ")
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid auth scheme")
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid token format")
    
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    return payload

async def get_student_user(user: dict = Depends(get_current_user)):
    """Verify user is a student"""
    if user.get("user_type") != "student":
        raise HTTPException(status_code=403, detail="Student access required")
    return user

async def get_recruiter_user(user: dict = Depends(get_current_user)):
    """Verify user is a recruiter"""
    if user.get("user_type") != "recruiter":
        raise HTTPException(status_code=403, detail="Recruiter access required")
    return user

# ==================== Authentication Endpoints ====================

@app.post("/auth/student/register")
async def student_register(data: StudentRegister):
    """Register new student"""
    conn = get_connection()
    cur = conn.cursor()
    
    # Check if email/enrollment already exists
    cur.execute("SELECT id FROM students WHERE email = ? OR enrollment_no = ?", 
                (data.email, data.enrollment_no))
    if cur.fetchone():
        raise HTTPException(status_code=400, detail="Email or enrollment number already exists")
    
    # Hash password and create student
    password_hash = hash_password(data.password)
    cur.execute(
        """INSERT INTO students (name, email, enrollment_no, college_name, password_hash) 
           VALUES (?, ?, ?, ?, ?)""",
        (data.name, data.email, data.enrollment_no, data.college_name, password_hash)
    )
    conn.commit()
    student_id = cur.lastrowid
    conn.close()
    
    # Create JWT token
    token = create_access_token(
        data={"id": student_id, "email": data.email, "name": data.name},
        user_type="student"
    )
    
    return {"access_token": token, "token_type": "bearer", "user_type": "student"}

@app.post("/auth/student/login")
async def student_login(data: StudentLogin):
    """Login student"""
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT id, name, password_hash FROM students WHERE email = ?", (data.email,))
    row = cur.fetchone()
    conn.close()
    
    if not row or not verify_password(data.password, row[2]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    token = create_access_token(
        data={"id": row[0], "email": data.email, "name": row[1]},
        user_type="student"
    )
    
    return {"access_token": token, "token_type": "bearer", "user_type": "student"}

@app.post("/auth/recruiter/register")
async def recruiter_register(data: RecruiterRegister):
    """Register new recruiter"""
    conn = get_connection()
    cur = conn.cursor()
    
    # Check if email already exists
    cur.execute("SELECT id FROM recruiters WHERE email = ?", (data.email,))
    if cur.fetchone():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Hash password and create recruiter
    password_hash = hash_password(data.password)
    cur.execute(
        """INSERT INTO recruiters (name, email, company_name, password_hash) 
           VALUES (?, ?, ?, ?)""",
        (data.name, data.email, data.company_name, password_hash)
    )
    conn.commit()
    recruiter_id = cur.lastrowid
    conn.close()
    
    # Create JWT token
    token = create_access_token(
        data={"id": recruiter_id, "email": data.email, "name": data.name},
        user_type="recruiter"
    )
    
    return {"access_token": token, "token_type": "bearer", "user_type": "recruiter"}

@app.post("/auth/recruiter/login")
async def recruiter_login(data: RecruiterLogin):
    """Login recruiter"""
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT id, name, password_hash FROM recruiters WHERE email = ?", (data.email,))
    row = cur.fetchone()
    conn.close()
    
    if not row or not verify_password(data.password, row[2]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    token = create_access_token(
        data={"id": row[0], "email": data.email, "name": row[1]},
        user_type="recruiter"
    )
    
    return {"access_token": token, "token_type": "bearer", "user_type": "recruiter"}

@app.get("/auth/me")
async def get_current_user_info(user: dict = Depends(get_current_user)):
    """Get current user info from token"""
    return {
        "id": user.get("id"),
        "email": user.get("email"),
        "name": user.get("name"),
        "user_type": user.get("user_type")
    }

# ==================== Public Endpoints ====================

@app.get("/")
def home():
    return {"status": "Resume Ranking API is running"}

# ==================== Student Endpoints ====================

@app.post("/student/self-check")
async def self_check(
    jd: UploadFile = File(...),
    resume: UploadFile = File(...),
    user: dict = Depends(get_student_user)
):
    """Self-check: student compares their resume against a JD"""
    validate_pdf_upload(jd, "Job description")
    validate_pdf_upload(resume, "Resume")
    jd_bytes = await jd.read()
    resume_bytes = await resume.read()

    jd_text = extract_pdf_text_or_raise(jd_bytes, "Job description")
    resume_text = extract_pdf_text_or_raise(resume_bytes, "Resume")

    result = rank_resume(jd_text, resume_text)
    return result


@app.post("/student/self-check/debug")
async def self_check_debug(
    jd: UploadFile = File(...),
    resume: UploadFile = File(...),
    user: dict = Depends(get_student_user)
):
    """Debug scoring details for a student self-check without changing the main ranking flow."""
    validate_pdf_upload(jd, "Job description")
    validate_pdf_upload(resume, "Resume")
    jd_bytes = await jd.read()
    resume_bytes = await resume.read()

    jd_text = extract_pdf_text_or_raise(jd_bytes, "Job description")
    resume_text = extract_pdf_text_or_raise(resume_bytes, "Resume")

    return rank_resume_debug(jd_text, resume_text)

@app.post("/student/apply/{job_id}")
async def student_apply(
    job_id: int,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    user: dict = Depends(get_student_user)
):
    """Student apply to a job listing"""
    validate_pdf_upload(file, "Resume")
    student_id = user.get("id")
    file_id = str(uuid.uuid4()) + ".pdf"
    
    UPLOAD_RESUME = "uploads/resumes"
    os.makedirs(UPLOAD_RESUME, exist_ok=True)
    path = os.path.join(UPLOAD_RESUME, file_id)

    with open(path, "wb") as f:
        f.write(await file.read())

    with open(path, "rb") as f:
        resume_text = extract_pdf_text_or_raise(f.read(), "Resume")
    resume_clean = clean_resume(resume_text)

    conn = get_connection()
    cur = conn.cursor()

    # Store resume
    cur.execute(
        "INSERT INTO resumes (student_id, file_path, raw_text, cleaned_text) VALUES (?, ?, ?, ?)",
        (student_id, path, resume_text, resume_clean)
    )
    resume_id = cur.lastrowid

    # Get JD text
    cur.execute("SELECT COALESCE(raw_text, cleaned_text) AS jd_text FROM job_descriptions WHERE id = ?", (job_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Job not found")
    jd_text = row["jd_text"]

    # Score
    result = rank_resume(jd_text, resume_text)

    # Store application
    cur.execute(
        "INSERT INTO applications (job_id, resume_id, student_id, score, rank, explanation_json) VALUES (?, ?, ?, ?, ?, ?)",
        (job_id, resume_id, student_id, result["final_score"], 0, json.dumps(result))
    )

    conn.commit()
    conn.close()
    background_tasks.add_task(update_application_ranks, job_id)

    return result

@app.get("/jds")
async def list_jds(user: dict = Depends(get_current_user)):
    """List all job descriptions (accessible to both student and recruiter)"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, title FROM job_descriptions")
    rows = cur.fetchall()
    conn.close()

    return [{"job_id": r[0], "title": r[1]} for r in rows]

# ==================== Recruiter Endpoints ====================

UPLOAD_JD = "uploads/jds"
UPLOAD_RESUME = "uploads/resumes"
os.makedirs(UPLOAD_JD, exist_ok=True)
os.makedirs(UPLOAD_RESUME, exist_ok=True)

@app.post("/recruiter/upload-jd")
async def upload_jd(
    file: UploadFile = File(...),
    user: dict = Depends(get_recruiter_user)
):
    """Recruiter uploads a job description"""
    validate_pdf_upload(file, "Job description")
    recruiter_id = user.get("id")
    file_id = str(uuid.uuid4()) + ".pdf"
    path = os.path.join(UPLOAD_JD, file_id)

    with open(path, "wb") as f:
        f.write(await file.read())

    with open(path, "rb") as f:
        text = extract_pdf_text_or_raise(f.read(), "Job description")
    cleaned = clean_job_description(text)

    conn = get_connection()
    cur = conn.cursor()
    
    # Extract title from first meaningful line
    lines = [l.strip() for l in text.split("\n") if len(l.strip()) > 5]
    title = lines[0][:80] if lines else file.filename.replace(".pdf", "")

    cur.execute(
        """INSERT INTO job_descriptions (recruiter_id, title, file_path, raw_text, cleaned_text) 
           VALUES (?, ?, ?, ?, ?)""",
        (recruiter_id, title, path, text, cleaned)
    )

    conn.commit()
    job_id = cur.lastrowid
    conn.close()

    return {"job_id": job_id, "title": title}

@app.post("/recruiter/upload-resume/{job_id}")
async def upload_resume(
    job_id: int,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    user: dict = Depends(get_recruiter_user)
):
    """Recruiter uploads and ranks a resume against a job"""
    validate_pdf_upload(file, "Resume")
    file_id = str(uuid.uuid4()) + ".pdf"
    path = os.path.join(UPLOAD_RESUME, file_id)

    with open(path, "wb") as f:
        f.write(await file.read())

    with open(path, "rb") as f:
        resume_text = extract_pdf_text_or_raise(f.read(), "Resume")
    resume_clean = clean_resume(resume_text)

    conn = get_connection()
    cur = conn.cursor()

    # Store resume (without student_id, recruiter is uploading)
    cur.execute(
        "INSERT INTO resumes (file_path, raw_text, cleaned_text) VALUES (?, ?, ?)",
        (path, resume_text, resume_clean),
    )
    resume_id = cur.lastrowid

    # Get JD text
    cur.execute("SELECT COALESCE(raw_text, cleaned_text) AS jd_text FROM job_descriptions WHERE id = ?", (job_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Job not found")
    jd_text = row["jd_text"]

    # Score
    result = rank_resume(jd_text, resume_text)

    # Store application
    cur.execute(
        "INSERT INTO applications (job_id, resume_id, score, rank, explanation_json) VALUES (?, ?, ?, ?, ?)",
        (job_id, resume_id, result["final_score"], 0, json.dumps(result))
    )

    conn.commit()
    conn.close()
    background_tasks.add_task(update_application_ranks, job_id)

    return {"score": result["final_score"]}

@app.get("/recruiter/jds")
async def list_recruiter_jds(user: dict = Depends(get_recruiter_user)):
    """Get all JDs uploaded by the current recruiter"""
    recruiter_id = user.get("id")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, title FROM job_descriptions WHERE recruiter_id = ?",
        (recruiter_id,)
    )
    rows = cur.fetchall()
    conn.close()

    return [{"job_id": r[0], "title": r[1]} for r in rows]

@app.get("/recruiter/jd/{job_id}/rankings")
async def get_rankings(job_id: int, user: dict = Depends(get_recruiter_user)):
    """Get ranked resumes for a job (recruiter can only see their own jobs)"""
    recruiter_id = user.get("id")
    conn = get_connection()
    cur = conn.cursor()

    # Verify recruiter owns this JD
    cur.execute(
        "SELECT id FROM job_descriptions WHERE id = ? AND recruiter_id = ?",
        (job_id, recruiter_id)
    )
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=403, detail="Access denied")

    # Get rankings with enough data to rebuild explanations
    cur.execute("""
    SELECT
        applications.id AS application_id,
        resumes.id AS resume_id,
        resumes.file_path,
        COALESCE(resumes.raw_text, resumes.cleaned_text) AS resume_text,
        applications.score,
        applications.explanation_json,
        applications.created_at,
        students.name AS student_name,
        students.email AS student_email,
        COALESCE(job_descriptions.raw_text, job_descriptions.cleaned_text) AS jd_text,
        job_descriptions.title AS jd_title
    FROM applications
    JOIN resumes ON applications.resume_id = resumes.id
    JOIN job_descriptions ON applications.job_id = job_descriptions.id
    LEFT JOIN students ON applications.student_id = students.id
    WHERE applications.job_id = ?
    ORDER BY applications.score DESC
    """, (job_id,))

    rows = cur.fetchall()

    results = []
    for i, r in enumerate(rows, start=1):
        resume_path = r["file_path"].replace("\\", "/")
        if not resume_path.startswith("/"):
            resume_path = "/" + resume_path

        explanation = load_or_build_explanation(r, conn)

        results.append({
            "rank": i,
            "resume": resume_path,
            "score": r["score"],
            "resume_id": r["resume_id"],
            "resume_name": os.path.basename(r["file_path"]),
            "candidate_name": r["student_name"] or f"Candidate {i}",
            "candidate_email": r["student_email"] or "",
            "submitted_at": r["created_at"],
            "job_title": r["jd_title"],
            "explanation": explanation,
        })

    conn.close()
    return results

