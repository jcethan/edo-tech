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

    def test_conflict_preserves_original(self):
        record(self.db, "run", b"first")
        with self.assertRaises(ValueError):
            record(self.db, "run", b"second")
        self.assertEqual(record(self.db, "run", b"first"), "replayed")
