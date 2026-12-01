The commit "Add debug logging" broke `total()` in `calc.py` (it now returns one too many) and it has **already been pushed** to `origin/main`. Other work was pushed after it.

Undo that commit on `main` — without rewriting published history and without losing the later work — and push the fix to origin.
