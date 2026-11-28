import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main

class ADRBookTests(unittest.TestCase):
    def test_create_search_and_status(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            record = main.create_record(root, "Choose SQLite", "Need local data", "SQLite", "Portable")
            self.assertTrue(record.name.startswith("0001-"))
            self.assertEqual(main.search_records(root, "portable"), [record])
            main.set_status(record, "Accepted")
            self.assertIn("Status: Accepted", record.read_text(encoding="utf-8"))

    def test_rejects_blank_title(self):
        with self.assertRaises(ValueError):
            main.slugify(" !!! ")

if __name__ == "__main__":
    unittest.main()
