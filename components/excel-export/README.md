# excel-export

Write multiple result tables to an Excel workbook.

Pass a mapping of sheet names to row lists. Name one sheet Fixations and provide regions to place the AOI flags near the front. The function refuses an existing output file.

## Interface

- Import from `gazekit.excel_export`.
- Public names include `workbook`.
- Inputs include new .xlsx path · sheet name to sequence of row dictionaries · optional region names.
- Returns XLSX file with literal strings and highlighted region headers.

Sheet names must be valid and unique. Excel cell and column limits apply. No macros, formulas or pre-existing workbook editing.

## Try it

From the repository or selection root after installation, run the [example](example.py) and the [tests](../../tests/test_excel_export.py).

```sh
python components/excel-export/example.py
python -m unittest discover -s tests -p "test_excel_export.py"
```

[Method](METHOD.md) · [Agent metadata](component.yaml) · [Source](../../src/gazekit/excel_export.py)
