#!/bin/sh
# Gate: build (tokens -> CSV -> figures -> chapter -> Style Dictionary) -> ruff -> mypy -> pytest.
# Writes docs/test-results.txt and exits non-zero if ANY step fails.
#
# The previous version piped the whole block into `tee`, and `sh` (dash) reports
# only the last command's status for a pipeline, so a failing ruff/mypy/pytest
# still exited 0 and CI stayed green. Output now goes to a temp file, every step
# status is remembered, and `tee` is not in the status path.
set -u
cd "$(dirname "$0")/.." || exit 2

OUT=docs/test-results.txt
TMP=$(mktemp) || exit 2
trap 'rm -f "$TMP"' EXIT INT TERM
status=0

run() {
  printf '$ %s\n' "$*" >>"$TMP"
  if "$@" >>"$TMP" 2>&1; then
    printf '[exit 0]\n\n' >>"$TMP"
  else
    code=$?
    printf '[exit %s]\n\n' "$code" >>"$TMP"
    status=1
  fi
}

run python3 scripts/build_all.py
run python3 -m ruff check .
run python3 -m mypy
run python3 -m pytest -v

# Absolute paths of the machine that ran the gate are normalised so the file can
# ship with the delivery; this is the only edit applied to the raw output.
{
  echo "# test run: $(date -u '+%Y-%m-%dT%H:%M:%SZ')"
  echo "# absolute environment paths are shown as <env>/ or <repo>/"
  echo
  sed -E \
    -e 's#(/[A-Za-z0-9_.@+-]+)*/(site-packages|dist-packages)/#<env>/#g' \
    -e 's#/workspace[^ :"]*#<repo>#g' \
    -e 's#/opt/hostedtoolcache[^ :"]*#<env>#g' \
    -e 's#/home/runner/[^ :"]*#<repo>#g' \
    "$TMP"
} >"$OUT"

if [ "$status" -ne 0 ]; then
  echo "GATE FAILED — see $OUT" >&2
  exit 1
fi
echo "GATE PASSED — see $OUT"
