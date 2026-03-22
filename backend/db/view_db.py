from db.database import get_connection

conn = get_connection()
cur = conn.cursor()

# View all tables
print("=== JOB DESCRIPTIONS ===")
cur.execute("SELECT * FROM job_descriptions")
for row in cur.fetchall():
    print(row)

print("\n=== RESUMES ===")
cur.execute("SELECT * FROM resumes")
for row in cur.fetchall():
    print(row)

print("\n=== APPLICATIONS ===")
cur.execute("SELECT * FROM applications")
for row in cur.fetchall():
    print(row)

conn.close()