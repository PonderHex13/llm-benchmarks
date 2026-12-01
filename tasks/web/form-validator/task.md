`src/validate.js` (ES module) validates the sign-up form. QA found bugs, and we need one new validator.

Fix:
1. `validateEmail` accepts `a@b` and `john@@example.com`. Rule: exactly one `@`, non-empty local part, domain contains a dot, no spaces. Leading/trailing whitespace is trimmed before checking.
2. `validatePassword` should return **all** problems as an array of codes, not stop at the first one. Codes: `too_short` (< 10 chars), `no_digit`, `no_upper`, `no_lower`. A valid password returns `[]`.

Add:
3. `validatePhone(value)` – export it. Accepts international numbers: optional spaces, dashes and parentheses are ignored; must then be `+` followed by 8–15 digits. Returns the normalized number (e.g. `+38641123456`) or `null` if invalid.

Keep the existing exports and their names.
