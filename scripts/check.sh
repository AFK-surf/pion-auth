#!/bin/sh
# Run the same locked gates locally and in CI.
set -eu
cd "$(dirname "$0")/.."
start_s=$(date +%s)
env_setup=$(sh scripts/ensure-pionc.sh --env)
eval "$env_setup"
pinned_sha=$(tr -d '[:space:]' < TOOLCHAIN)
if [ "$PION_BUILD_SHA" != "$pinned_sha" ]; then
  echo "Expected the pinned Pion toolchain ($pinned_sha), got $PION_BUILD_SHA" >&2
  exit 1
fi
echo "Pion $PION_BUILD_SHA"
pionc --version

run() {
  elapsed=$(( $(date +%s) - start_s ))
  echo "[${elapsed}s] $*"
  "$@"
}

run pionc fmt --check --json .
run python3 scripts/check-hygiene.py
run pionc check --locked --include-tests --json .
run pionc test --locked --json .
run pionc test --release --locked --json .
total=$(( $(date +%s) - start_s ))
echo "All checks passed in ${total}s"
