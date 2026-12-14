import unittest
from src.starter import classify


class ClassifierTest(unittest.TestCase):
    def test_closed_schema(self):
        self.assertEqual(classify("sample", lambda _: '{"label":"bug"}'), "bug")
        for raw in ("", "[]", '{"label":"bug","action":"send"}', '{"label":"bug","label":"feature"}'):
            self.assertEqual(classify("sample", lambda _: raw), "review")

    def test_transport_and_invalid_depth(self):
        def disconnected(_):
            raise ConnectionError

        self.assertEqual(classify("sample", disconnected), "review")
        self.assertEqual(classify("sample", lambda _: "[" * 5000 + "]" * 5000), "review")

    def test_timeout_or_empty_needs_review(self):
        def unavailable(_):
            raise TimeoutError

        self.assertEqual(classify("sample", unavailable), "review")
        self.assertEqual(classify("", lambda _: self.fail("unexpected call")), "review")
