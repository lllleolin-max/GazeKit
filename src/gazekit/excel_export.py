"""Literal Excel tables, preserving text IDs and nanosecond timestamps."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path


def workbook(
    path: str | Path,
    tables: Mapping[str, Sequence[dict]],
    *,
    regions: Sequence[str] = (),
) -> None:
    """Write a new XLSX file. Table headers are the ordered union of row keys."""
    import xlsxwriter

    if not tables:
        raise ValueError("Provide at least one table")
    options = {
        "constant_memory": True,
        "strings_to_formulas": False,
        "strings_to_urls": False,
    }
    with Path(path).open("xb") as stream, xlsxwriter.Workbook(stream, options) as book:
        header = book.add_format(
            {"bold": True, "font_color": "white", "bg_color": "#313844"}
        )
        aoi = book.add_format(
            {"bold": True, "font_color": "white", "bg_color": "#B21F34"}
        )
        pct = book.add_format({"num_format": "0.00%"})
        for title, records in tables.items():
            keys = list(dict.fromkeys(k for row in records for k in row))
            if title == "Fixations":
                first = [
                    "participant_number",
                    "fixation_id",
                    "duration_ms",
                    "face",
                    *regions,
                    "nonface",
                    "other_face",
                    "valid_gaze_count",
                ]
                keys = list(dict.fromkeys([k for k in first if k in keys] + keys))
            if len(keys) > 16_384:
                raise ValueError("Too many columns for Excel")
            for offset in range(0, max(1, len(records)), 1_048_575):
                suffix = f" {offset // 1_048_575 + 1}" if offset else ""
                sheet = book.add_worksheet(title + suffix)
                sheet.freeze_panes(1, min(2, len(keys)))
                sheet.hide_gridlines(2)
                for j, key in enumerate(keys):
                    sheet.set_column(j, j, max(16, min(len(key) + 3, 40)))
                    if sheet.write_string(0, j, key, aoi if key in regions else header):
                        raise ValueError("Cannot write Excel header")
                for i, row in enumerate(records[offset : offset + 1_048_575], 1):
                    for j, key in enumerate(keys):
                        value = row.get(key)
                        if value is None:
                            continue
                        if (
                            key.endswith(("_ns", "_id", " [ns]", " id"))
                            or key == "participant_number"
                            or (type(value) is int and abs(value) >= 10**15)
                        ):
                            value = str(value)
                        fmt = pct if key.endswith("_ratio") else None
                        if sheet.write(i, j, value, fmt):
                            raise ValueError(f"Excel cell too long in column {key}")
