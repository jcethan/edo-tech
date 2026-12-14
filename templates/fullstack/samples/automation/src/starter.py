"""Single local transaction. The caller owns the SQLite connection."""
import hashlib


def record(connection, job_id, payload):
    if not isinstance(job_id, str) or not job_id.strip() or not isinstance(payload, bytes):
        raise ValueError("Expected an ID and bytes")
    digest = hashlib.sha256(payload).hexdigest()
    with connection:
        connection.execute("CREATE TABLE IF NOT EXISTS receipts (id TEXT PRIMARY KEY, digest TEXT NOT NULL)")
        result = connection.execute(
            "INSERT INTO receipts VALUES (?, ?) ON CONFLICT(id) DO NOTHING", (job_id, digest)
        )
        if result.rowcount:
            return "created"
        stored = connection.execute("SELECT digest FROM receipts WHERE id=?", (job_id,)).fetchone()
        if stored != (digest,):
            raise ValueError("Different payload for this job")
        return "replayed"
