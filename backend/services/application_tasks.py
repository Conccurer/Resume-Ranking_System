from db.database import get_connection


def update_application_ranks(job_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT id
        FROM applications
        WHERE job_id = ?
        ORDER BY score DESC, created_at ASC
        """,
        (job_id,),
    )
    rows = cur.fetchall()

    for rank, row in enumerate(rows, start=1):
        cur.execute("UPDATE applications SET rank = ? WHERE id = ?", (rank, row["id"]))

    conn.commit()
    conn.close()
