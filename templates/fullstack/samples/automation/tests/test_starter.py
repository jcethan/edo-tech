import sqlite3
import unittest
from src.starter import record


class ReceiptTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)

    def test_replay(self):
        self.assertEqual(record(self.db, "run", b"first"), "created")
        self.assertEqual(record(self.db, "run", b"first"), "replayed")
        self.assertEqual(self.db.execute("SELECT count(*) FROM receipts").fetchone(), (1,))

    def test_nested_transaction_and_rows(self):
        self.db.row_factory = sqlite3.Row
        self.db.execute("CREATE TABLE caller (value INTEGER)")
        self.db.execute("BEGIN")
        self.db.execute("INSERT INTO caller VALUES (1)")
        self.assertEqual(record(self.db, "nested", b"a"), "created")
        self.assertTrue(self.db.in_transaction)
        self.assertEqual(record(self.db, "nested", b"a"), "replayed")
        with self.assertRaises(ValueError):
            record(self.db, "nested", b"b")
        self.assertEqual(self.db.execute("SELECT count(*) FROM caller").fetchone()[0], 1)
        self.db.execute("ROLLBACK")
        self.assertEqual(self.db.execute("SELECT count(*) FROM caller").fetchone()[0], 0)

    def test_conflict_preserves_original(self):
        record(self.db, "run", b"first")
        with self.assertRaises(ValueError):
            record(self.db, "run", b"second")
        self.assertEqual(record(self.db, "run", b"first"), "replayed")
