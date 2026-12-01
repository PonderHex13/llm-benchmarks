from checklib import WS, check, done, pytest_each
pytest_each()
src = (WS / "notes/cli.py").read_text()
check("storage.list_notes" in src or "list_notes(" in src, "CLI uses storage.list_notes")
check("json.load" not in src and "read_text" not in src and "open(args.db" not in src, "CLI does not read the DB file directly")
done()
