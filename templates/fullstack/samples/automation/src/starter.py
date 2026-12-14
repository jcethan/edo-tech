"""Single local transaction. The caller owns the SQLite connection."""
import hashlib


def record(connection, job_id, payload):
    if not isinstance(job_id, str) or not job_id.strip() or not isinstance(payload, bytes):
        raise ValueError("Expected an ID and bytes")
    digest = hashlib.sha256(payload).hexdigest()
    cursor = connection.cursor()
    cursor.row_factory = None
    cursor.execute("SAVEPOINT edo_receipt")
    try:
        cursor.execute("CREATE TABLE IF NOT EXISTS receipts (id TEXT PRIMARY KEY, digest TEXT NOT NULL)")
        result = cursor.execute(
            "INSERT INTO receipts VALUES (?, ?) ON CONFLICT(id) DO NOTHING", (job_id, digest)
        )
        inserted = result.rowcount == 1
        if not inserted:
            stored = cursor.execute("SELECT digest FROM receipts WHERE id=?", (job_id,)).fetchone()
            if stored != (digest,):
                raise ValueError("Different payload for this job")
    except BaseException:
        # An interrupted job must not release a partial write as a successful commit.
        cursor.execute("ROLLBACK TO edo_receipt")
        raise
    finally:
        cursor.execute("RELEASE edo_receipt")
        cursor.close()
    return "created" if inserted else "replayed"
