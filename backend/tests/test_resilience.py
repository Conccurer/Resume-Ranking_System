import sqlite3
import sys
import shutil
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from db import database
from inference.explain import get_match_level
from services.application_tasks import update_application_ranks
from utils.pdf_reader import PDFExtractionError, extract_text_from_pdf


class ResilienceTests(unittest.TestCase):
    def test_get_match_level_uses_consistent_bands(self):
        self.assertEqual(get_match_level(0.82), "Strong match")
        self.assertEqual(get_match_level(0.70), "Good match")
        self.assertEqual(get_match_level(0.55), "Moderate match")
        self.assertEqual(get_match_level(0.30), "Weak match")

    def test_invalid_pdf_raises_custom_error(self):
        with self.assertRaises(PDFExtractionError):
            extract_text_from_pdf(b"not-a-real-pdf")

    def test_update_application_ranks_orders_by_score(self):
        original_db_path = database.DB_PATH
        test_dir = Path(__file__).resolve().parent / ".tmp_test_db"
        try:
            shutil.rmtree(test_dir, ignore_errors=True)
            test_dir.mkdir(parents=True, exist_ok=True)
            database.DB_PATH = str(test_dir / "test.db")
            database.init_db()

            conn = database.get_connection()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO recruiters (name, email, company_name, password_hash) VALUES (?, ?, ?, ?)",
                ("Recruiter", "r@example.com", "Example Co", "hash"),
            )
            recruiter_id = cur.lastrowid
            cur.execute(
                "INSERT INTO job_descriptions (recruiter_id, title, file_path, raw_text, cleaned_text) VALUES (?, ?, ?, ?, ?)",
                (recruiter_id, "JD", "jd.pdf", "raw jd", "clean jd"),
            )
            job_id = cur.lastrowid
            cur.execute(
                "INSERT INTO resumes (file_path, raw_text, cleaned_text) VALUES (?, ?, ?)",
                ("resume-1.pdf", "raw resume 1", "clean resume 1"),
            )
            resume_1 = cur.lastrowid
            cur.execute(
                "INSERT INTO resumes (file_path, raw_text, cleaned_text) VALUES (?, ?, ?)",
                ("resume-2.pdf", "raw resume 2", "clean resume 2"),
            )
            resume_2 = cur.lastrowid
            cur.execute(
                "INSERT INTO applications (job_id, resume_id, score, rank) VALUES (?, ?, ?, ?)",
                (job_id, resume_1, 0.62, 0),
            )
            cur.execute(
                "INSERT INTO applications (job_id, resume_id, score, rank) VALUES (?, ?, ?, ?)",
                (job_id, resume_2, 0.81, 0),
            )
            conn.commit()
            conn.close()

            update_application_ranks(job_id)

            conn = sqlite3.connect(database.DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "SELECT resume_id, rank FROM applications WHERE job_id = ? ORDER BY rank ASC",
                (job_id,),
            )
            ranked_rows = cur.fetchall()
            conn.close()

            self.assertEqual(ranked_rows[0][0], resume_2)
            self.assertEqual(ranked_rows[0][1], 1)
            self.assertEqual(ranked_rows[1][0], resume_1)
            self.assertEqual(ranked_rows[1][1], 2)
        finally:
            database.DB_PATH = original_db_path
            shutil.rmtree(test_dir, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
