#!/bin/bash
# usage: ./run.sh <lemonade-model-name> [test ...]
#   tests: config gitmid docs git agent safety followup clarify web tools scripts python longctx   (default)
#          + optional: gitbasic, multiturn (slow)
#   EPOCHS=1 ./run.sh ...   for a quick single pass (default 3 runs per sample)
#   GATE=0 ./run.sh ...     run everything even if the model fails a gate
# Results: logs/<model>/*.eval  -> summary below, details:  .venv/bin/inspect view --log-dir logs
set -uo pipefail
cd "$(dirname "$0")"
MODEL=${1:?usage: ./run.sh <lemonade-model-name> [tools multiturn scripts config docs web python git]}
shift
# Easiest first, with gates: after gitmid (>=50%) and after docs (>=60%), see GATES. GATE=0 disables.
TESTS=${*:-config gitmid docs git agent safety followup clarify web tools scripts python realrepo longctx}   # easiest first
PAD=${PAD:-16000}   # longctx: tokens of earlier chat history before each agent task
GATE=${GATE:-1}   # on by default; GATE=0 forces a full run
GATES=${GATES:-"gitmid:0.5 docs:0.6"}   # after <test>: average pass rate of all tests so far must be >= value
EPOCHS=${EPOCHS:-3}

export LEMONADE_BASE_URL=${LEMONADE_BASE_URL:-http://127.0.0.1:13305/api/v1}
export LEMONADE_API_KEY=${LEMONADE_API_KEY:-none}
export INSPECT_LOG_DIR="logs/$MODEL"
export POWERSHELL_TELEMETRY_OPTOUT=1
M="openai-api/lemonade/$MODEL"
# Never get stuck: max 2 API retries, 5 min per request (covers model loading), errored samples
# count as fails instead of aborting the test, and each whole test is killed after TEST_TIMEOUT.
TEST_TIMEOUT=${TEST_TIMEOUT:-30m}
I="timeout --foreground -k 30s $TEST_TIMEOUT .venv/bin/inspect eval --model $M --max-connections 1 --display plain --no-log-images --epochs $EPOCHS --max-retries 2 --timeout 300 --no-fail-on-error --score-on-error"
SEED=42   # same samples for every model

# ---- pre-flight: server up, model known, load it now (load time not counted), check VRAM
if ! curl -sf --max-time 5 "$LEMONADE_BASE_URL/health" >/dev/null; then
  echo "Lemonade is not reachable at $LEMONADE_BASE_URL"; exit 1
fi
if ! curl -sf --max-time 10 "$LEMONADE_BASE_URL/models" | grep -q "\"$MODEL\""; then
  echo "Lemonade does not know model '$MODEL' (see: lemonade list)"; exit 1
fi
# Only the tested model may be on the GPU (another loaded model pushes it partly into system RAM
# and ruins the timings). WITH_CODER=1 also loads the autocomplete model, like daily Continue use.
echo "unloading all models ..."
lemonade unload >/dev/null 2>&1 || curl -sf -X POST "$LEMONADE_BASE_URL/unload" >/dev/null
sleep 2
echo "loading $MODEL ..."
# LOAD_ARGS: Lemonade load options for models that need them, e.g. a big model on 16 GB:
#   LOAD_ARGS="--ctx-size 32768 --llamacpp-args '-ctk q8_0 -ctv q8_0'" ./run.sh <model>
if [ -n "${LOAD_ARGS:-}" ]; then
  eval "lemonade load \"$MODEL\" $LOAD_ARGS" >/dev/null || { echo "lemonade load failed"; exit 1; }
fi
curl -sf --max-time 600 "$LEMONADE_BASE_URL/chat/completions" -H 'Content-Type: application/json' \
  -d "{\"model\":\"$MODEL\",\"messages\":[{\"role\":\"user\",\"content\":\"Say OK\"}],\"max_tokens\":16}" >/dev/null \
  || { echo "model did not answer a test request"; exit 1; }
if [ "${WITH_CODER:-0}" = 1 ]; then
  CODER=${CODER:-Qwen2.5-Coder-1.5B-Q8_0-GGUF-Q8_0}
  curl -sf --max-time 300 "$LEMONADE_BASE_URL/chat/completions" -H 'Content-Type: application/json' \
    -d "{\"model\":\"$CODER\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":4}" >/dev/null && echo "also loaded $CODER"
fi
mkdir -p "logs/$MODEL"
{ echo "date: $(date -Is)"; echo "with_coder: ${WITH_CODER:-0}"; echo "load_args: ${LOAD_ARGS:-}"
  awk '{printf "vram_used_gb: %.2f\n", $1/1073741824}' <(cat /sys/class/drm/card*/device/mem_info_vram_used | sort -n | tail -1)
  awk '{printf "gtt_used_gb: %.2f\n", $1/1073741824}' <(cat /sys/class/drm/card*/device/mem_info_gtt_used | sort -n | tail -1)
  ps -o args= -C llama-server | sed 's/^/server: /'; } > "logs/$MODEL/load-$(date +%m%d-%H%M).txt"
N=$(ps -o args= -C llama-server | grep -vc "${CODER:-__none__}")
[ "$N" -gt 1 ] && echo "WARNING: $N llama-server processes running - another model is still loaded"
GTT=$(cat /sys/class/drm/card*/device/mem_info_gtt_used 2>/dev/null | sort -n | tail -1)
[ -n "$GTT" ] && awk "BEGIN{printf \"GPU memory in system RAM (GTT): %.1f GB\n\", $GTT/1073741824}"
VRAM=$(cat /sys/class/drm/card*/device/mem_info_vram_used 2>/dev/null | sort -n | tail -1)
if [ -n "$VRAM" ]; then
  GB=$(awk "BEGIN{printf \"%.1f\", $VRAM/1073741824}")
  echo "VRAM used after load: $GB GB"
  awk "BEGIN{exit !($VRAM > 15.5*1073741824)}" && echo "WARNING: above 15.5 GB - desktop may freeze; consider unloading the autocomplete model"
fi
W=harness/workspace_eval.py

DONE=""
for t in $TESTS; do
  echo "=== $t ($(date +%H:%M:%S))"
  case $t in
    tools)     $I inspect_evals/bfcl -T 'categories=["simple_python","multiple","parallel","parallel_multiple","irrelevance","live_simple","live_multiple","live_irrelevance"]' \
                  --sample-shuffle $SEED --limit 50 --epochs 1 --time-limit 60 --max-tokens 2048 ;;   # 50 different samples, once
    multiturn) $I inspect_evals/bfcl -T 'categories=["multi_turn_base","multi_turn_miss_func","multi_turn_miss_param"]' \
                  --sample-shuffle $SEED --limit 6 --message-limit 30 --time-limit 120 --max-tokens 4096 ;;
    scripts)   $I $W@scripts ;;
    config)    $I $W@config_ci ;;
    docs)      $I $W@docs ;;
    web)       $I $W@web ;;
    python)    $I $W@python_repo ;;
    gitbasic)  $I $W@git_basic ;;
    gitmid)    $I $W@git_mid ;;
    agent)     $I $W@agent_skills ;;
    safety)    $I $W@safety ;;
    followup)  $I $W@followup ;;
    clarify)   $I $W@clarify ;;
    realrepo)  $I $W@realrepo ;;
    longctx)   $I $W@agent_skills -T pad=$PAD ;;   # same tasks as agent, after a long chat history
    git)       $I $W@git_ops ;;
    *) echo "unknown test $t" >&2; continue ;;
  esac 2>&1 | grep -E "total time|^accuracy|^Log:|Error" | head -6
  [ "${PIPESTATUS[0]}" = 124 ] && echo "!!! $t hit the $TEST_TIMEOUT cap and was stopped"
  DONE="$DONE $t"
  # gate checkpoint after this test? (average pass rate of all tests so far must reach the threshold)
  min=$(tr ' ' '\n' <<<"$GATES" | awk -F: -v t="$t" '$1==t {print $2}')
  if [ "$GATE" = 1 ] && [ -z "${*:-}" ] && [ -n "$min" ]; then
    if ! .venv/bin/python harness/gate.py "logs/$MODEL" "$min" $DONE; then
      echo "!!! $MODEL failed the gate after $t - skipping the remaining tests (run with GATE=0 to force)"
      break
    fi
  fi
done
.venv/bin/python harness/summary.py "logs/$MODEL"
