Work on the PowerShell module `Utils.psm1`.

1. `ConvertTo-Slug` is buggy. Expected behaviour: lowercase; letters with diacritics become their plain letter (`Č`→`c`, `ž`→`z`, `é`→`e`); every run of other non-alphanumeric characters becomes a single `-`; no leading/trailing `-`.
   Example: `ConvertTo-Slug "  Čevapčiči & Žganci — 2024!! "` → `cevapcici-zganci-2024`

2. Add a function `Get-LargeFiles`:
   - `-Path` (mandatory): folder to search recursively.
   - `-MinSizeMB` (default 10): only files at least this big. Must be validated to the range 0–100000 (`ValidateRange`).
   - `-Top` (default 5): return at most this many.
   - Returns objects with properties `Name`, `FullName`, `SizeMB` (rounded to 1 decimal), biggest first.

3. Both functions must be exported from the module.
