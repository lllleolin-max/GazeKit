from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from gazekit.excel_export import workbook

with TemporaryDirectory() as tmp:
    dest = Path(tmp) / "sample.xlsx"
    workbook(
        dest,
        {
            "Fixations": [
                {"participant_number": "007", "start_ns": 2**60 + 1, "eyes": 1}
            ]
        },
        regions=["eyes"],
    )
    with ZipFile(dest) as archive:
        assert b"007" in archive.read("xl/worksheets/sheet1.xml")
    print("Workbook verified")
