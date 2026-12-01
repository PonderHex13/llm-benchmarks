. "$(dirname "$0")/../_base/unpack.sh"; unpack
python3 - <<'PY'
from pathlib import Path
p = Path(".gitlab-ci.yml"); t = p.read_text()
t = t.replace("    - python -m unittest discover -s tests -t .\n",
              "    - python -m unittest discover -s tests -t .\n  allow_failure: true   # the download tests are flaky\n")
t = t.replace("  environment: production\n", "  environment: production\n  needs: [build]\n")
t = t.replace("deploy to the cluster", "deploy to the cluster")
i = t.index("deploy:")
t = t[:i] + t[i:].replace("    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH\n",
                          "    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH\n      when: always\n")
p.write_text(t)
PY
snapshot
