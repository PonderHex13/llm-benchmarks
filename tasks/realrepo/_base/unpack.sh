# Sourced by each realrepo task's setup.sh (cwd = workspace):
#   unpack   - extract the frozen crypto-dash snapshot (commit ca264b0 + CI + k8s files) into the workspace
#   snapshot - commit everything, so the model sees a clean git repo (planted changes are not visible in git diff)
BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
unpack() { tar -xzf "$BASE/crypto-dash.tar.gz" --strip-components=1; }
snapshot() { git init -q -b main && git add -A && git commit -qm "crypto-dash snapshot"; }
