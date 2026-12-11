#!/bin/bash
# Types each command visibly, then runs it for real. One continuous take.
export PS1='$ '
export UV_NO_PROGRESS=1
[ -n "$UV_NATIVE_TLS" ] && export UV_SYSTEM_CERTS=1; unset UV_NATIVE_TLS
cd /tmp/rec && rm -rf caveman-token-test
say() { printf '\033[1;36m# %s\033[0m\n' "$1"; sleep 1.2; }
run() {
  printf '\033[1;32m$\033[0m '
  for ((i=0;i<${#1};i++)); do printf '%s' "${1:$i:1}"; sleep 0.03; done
  printf '\n'; sleep 0.4
  eval "$1"
  sleep "${2:-2}"
}
clear
say "Caveman mode, tested. Fresh clone from GitHub."
run "git clone -q https://github.com/pavankalyan-Maturi/caveman-token-test && cd caveman-token-test" 1
run "uv sync -q" 1
say "1. Offline tests: no API key needed"
run "uv run pytest -q" 3
clear
say "2. Real API runs were made in GitHub Actions with a stored key. Their commits:"
run "git log --author=github-actions --format='%h %ad %s' --date=short | head -3" 3
say "3. One real call, straight from the results file"
run "sed -n 2p results/claude-haiku-5-5_run1.jsonl | python3 -m json.tool" 7
clear
say "4. All runs pooled: Haiku 5.5 x3, Sonnet 5.5 x1"
run "uv run python -m caveman.summary" 9
clear
say "5. Same idea inside an agent step, where input dominates"
run "uv run python -m caveman.bill" 9
say "Done. Caveman answers: about a third fewer output tokens. Caching: the bigger lever."
sleep 4
