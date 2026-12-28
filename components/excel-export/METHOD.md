# excel-export method

Columns follow first appearance across records. Timestamp and identifier fields are stored as text, including integer values of 16 or more digits. Supply IDs as strings to preserve leading zeros. Ratios are stored as fractions with a percentage format. Strings are written literally. Large worksheets split at 1,048,575 data rows plus one header. The exporter never recalculates fixation labels.

## Scope

Sheet names must be valid and unique. Excel cell and column limits apply. No macros, formulas or pre-existing workbook editing.

[Usage](README.md) · [Executable example](example.py)
