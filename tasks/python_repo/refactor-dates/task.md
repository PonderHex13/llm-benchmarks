Date parsing is copy-pasted in three modules (`app/invoices.py`, `app/reports.py`, `app/importer.py`), each with different bugs.

Refactor:
1. Create `app/dates.py` with one function `parse_date(value: str) -> datetime.date` that accepts, after trimming whitespace:
   - `2026-11-30` (ISO)
   - `30.11.2026` and `30. 11. 2026` (Slovenian style, optional spaces after the dots)
   - `30/11/2026` (day first)
   - `Nov 30, 2026` (English month abbreviation)
   Anything else (including impossible dates like `31.02.2026`) raises `ValueError`.
2. Replace the three private helpers with `parse_date` and delete the old helpers. The public functions of the three modules must keep their names and signatures.
3. No other module may call `strptime` or do its own date parsing.
