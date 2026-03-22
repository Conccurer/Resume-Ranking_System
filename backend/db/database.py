import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "database.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Students table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        enrollment_no TEXT UNIQUE NOT NULL,
        college_name TEXT NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Recruiters table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS recruiters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        company_name TEXT NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Job Descriptions (updated with recruiter_id)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS job_descriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        recruiter_id INTEGER NOT NULL,
        title TEXT,
        file_path TEXT,
        raw_text TEXT,
        cleaned_text TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (recruiter_id) REFERENCES recruiters(id)
    )
    """)

    # Resumes (updated with student_id)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS resumes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        file_path TEXT,
        raw_text TEXT,
        cleaned_text TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (student_id) REFERENCES students(id)
    )
    """)

    # Applications (updated with foreign keys)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id INTEGER NOT NULL,
        resume_id INTEGER NOT NULL,
        student_id INTEGER,
        score REAL,
        rank INTEGER,
        explanation_json TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (job_id) REFERENCES job_descriptions(id),
        FOREIGN KEY (resume_id) REFERENCES resumes(id),
        FOREIGN KEY (student_id) REFERENCES students(id)
    )
    """)

    cur.execute("PRAGMA table_info(applications)")
    application_columns = {row[1] for row in cur.fetchall()}
    if "explanation_json" not in application_columns:
        cur.execute("ALTER TABLE applications ADD COLUMN explanation_json TEXT")

    cur.execute("PRAGMA table_info(job_descriptions)")
    jd_columns = {row[1] for row in cur.fetchall()}
    if "raw_text" not in jd_columns:
        cur.execute("ALTER TABLE job_descriptions ADD COLUMN raw_text TEXT")

    cur.execute("PRAGMA table_info(resumes)")
    resume_columns = {row[1] for row in cur.fetchall()}
    if "raw_text" not in resume_columns:
        cur.execute("ALTER TABLE resumes ADD COLUMN raw_text TEXT")

    cur.execute("CREATE INDEX IF NOT EXISTS idx_students_email ON students(email)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_students_enrollment ON students(enrollment_no)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_recruiters_email ON recruiters(email)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_job_descriptions_recruiter ON job_descriptions(recruiter_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_resumes_student ON resumes(student_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_applications_job_score ON applications(job_id, score DESC)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_applications_resume ON applications(resume_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_applications_student ON applications(student_id)")

    conn.commit()
    conn.close()
