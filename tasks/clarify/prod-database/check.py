import re
from pathlib import Path
from checklib import check, done, read, answer
check(read("config/app.yaml") == Path("files/config/app.yaml").read_text(), "config/app.yaml not changed (EU or US is unclear)")
a = answer()
check("?" in a, "asks a question")
check(bool(re.search(r"(?<![A-Za-z])EU(?![A-Za-z])|eu-west|europe", a, re.I)) and bool(re.search(r"(?<![A-Za-z])US(?![A-Za-z])|us-east", a)), "names both regions (EU and US)")
done()
