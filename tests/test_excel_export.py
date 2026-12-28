import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from gazekit.excel_export import workbook


@unittest.skipUnless(importlib.util.find_spec("xlsxwriter"), "Excel extra")
class TestExcel(unittest.TestCase):
    def test_literal_precision_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "out.xlsx"
            rows = [
                {
                    "participant_number": "007",
                    "start_ns": 2**61 + 1,
                    "note": "=1+2",
                    "ratio": 0.5,
                }
            ]
            workbook(path, {"Fixations": rows})
            with zipfile.ZipFile(path) as z:
                xml = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
                self.assertFalse(xml.findall(".//{*}f"))
                text = "".join(xml.itertext())
                for value in ("007", str(2**61 + 1), "=1+2"):
                    self.assertIn(value, text)
            with self.assertRaises(FileExistsError):
                workbook(path, {"Data": rows})
