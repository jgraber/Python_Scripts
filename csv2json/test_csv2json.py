import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class CsvToJsonTests(unittest.TestCase):
    def convert(self, text, *args):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input.csv"
            source.write_bytes(text.encode("utf-8"))
            return subprocess.run(
                [sys.executable, Path(__file__).with_name("csv2json.py"), source, *args],
                capture_output=True,
            )

    def test_preserves_csv_values(self):
        result = self.convert('\ufeffid,name,note\r\n001,"Zürich, CH","a\r\nb"\r\n002,Zoë,\r\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [
            {"id": "001", "name": "Zürich, CH", "note": "a\r\nb"},
            {"id": "002", "name": "Zoë", "note": ""},
        ])

    def test_semicolon_delimiter(self):
        result = self.convert('id;name\n1;"A;B"\n', "--delimiter", ";")
        self.assertEqual(json.loads(result.stdout), [{"id": "1", "name": "A;B"}])

    def test_no_data_rows(self):
        for text in ("", "id,name\n"):
            self.assertEqual(json.loads(self.convert(text).stdout), [])

    def test_rejects_data_loss(self):
        for text in ("id,id\n1,2\n", "id,name\n1\n", "id\n1,2\n"):
            result = self.convert(text)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")
