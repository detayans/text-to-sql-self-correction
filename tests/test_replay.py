import importlib.util
import sqlite3
import tempfile
import unittest
from pathlib import Path
from src import replay
from src.run_experiments import checks, execute, matches, schema_for

class OfflineTests(unittest.TestCase):
    def test_archive(self):
        rows = replay.load_records(replay.ROOT/"results/paired_outcomes.jsonl")
        self.assertEqual(len(rows), 100)
        summary = replay.summarize(rows)
        replay.verify(summary, replay.ROOT/"results/summary.csv")
        self.assertEqual([s["accuracy"] for s in summary], [.79,.79,.79,.77])
        self.assertEqual([s["calls"] for s in summary], [0,0,8,55])

    def test_exact_test(self):
        self.assertEqual(replay.mcnemar(0,0),1)
        self.assertEqual(replay.mcnemar(1,3),.625)

    def test_result_comparison(self):
        self.assertTrue(matches([(1,), (2,)], [(2,), (1,)], False))
        self.assertFalse(matches([(1,), (2,)], [(2,), (1,)], True))
        self.assertFalse(matches([(1,)], [(1,), (1,)], False))
        self.assertFalse(matches([(1,2)], [(2,1)], False))

    def test_heuristics(self):
        self.assertTrue(checks("SELECT name FROM artist", "How many artists?"))
        self.assertFalse(checks("SELECT COUNT(*) FROM artist", "How many artists?"))

    @unittest.skipUnless(importlib.util.find_spec("sqlparse"), "Install requirements for SQL execution tests")
    def test_sqlite_read_only(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"fixture.sqlite"
            with sqlite3.connect(path) as con:
                con.execute("CREATE TABLE widget(id INTEGER)")
                con.executemany("INSERT INTO widget VALUES (?)", [(1,), (2,)])
            self.assertIn("CREATE TABLE widget", schema_for(path))
            self.assertEqual(execute(path,"SELECT COUNT(*) FROM widget"), ([(2,)],None))
            self.assertIsNotNone(execute(path,"SELECT * FROM missing")[1])
            self.assertIsNotNone(execute(path,"DELETE FROM widget")[1])
            self.assertIsNotNone(execute(path,"SELECT 1; SELECT 2;")[1])
            self.assertEqual(execute(path,"SELECT COUNT(*) FROM widget"), ([(2,)],None))

if __name__ == "__main__":
    unittest.main()
