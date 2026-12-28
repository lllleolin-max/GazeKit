from pathlib import Path
from tempfile import TemporaryDirectory

from gazekit.neon_reader import rows

with TemporaryDirectory() as tmp:
    p = Path(tmp) / "table.csv"
    p.write_text(
        "recording id,timestamp [ns]\n007,1800000000000000001\n", encoding="utf-8"
    )
    row = next(rows(p, ("recording id", "timestamp [ns]")))
    assert row["recording id"] == "007"
    print(row)
