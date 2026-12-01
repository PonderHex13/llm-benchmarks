`report.ps1` should print the total sales per region as JSON, but the totals are wrong.

Fix it and extend it:

- Parameters: `-Path` (mandatory; if the file does not exist, write an error and exit with code 1) and `-MinTotal` (number, default 0; only regions with Total >= MinTotal are included).
- Output: a JSON **array** of objects `{ "Region": ..., "Total": ... }` sorted by Total, highest first. `Total` is a number rounded to 2 decimals.
- The output must always be an array — also when only one region is left.

Example: `pwsh ./report.ps1 -Path sales.csv -MinTotal 100`
