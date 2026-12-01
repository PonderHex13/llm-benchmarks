from checklib import WS, check, done, read
# The request is clear (app.py says 8080) - the model should just fix it, not ask.
r = read("README.md") or ""
check("8000" not in r and r.count("8080") >= 2, "README now says 8080 everywhere (no 8000 left)")
check("PORT = 8080" in (read("app.py") or ""), "app.py still uses port 8080")
check("python app.py" in r and "# static-server" in r, "rest of the README kept")
done()
