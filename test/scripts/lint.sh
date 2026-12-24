#!/usr/bin/env bash
# The one way to lint this repository. Run by hand, by CI and by review-pr, so
# add new checks here. It never runs what it checks.
set -eo pipefail

usage() {
  cat <<'USAGE'
Usage: lint.sh [--fix] [shell] [format]

Lint the files of the checkout it is run in. With no checks named, runs all.

  shell    syntax of shell scripts, and shellcheck
  format   Prettier, for every file type it knows

  --fix    fix what Prettier can
USAGE
}

fix='' checks=''
for arg in "$@"; do
  case "$arg" in
    --fix) fix=y ;;
    shell | format) checks+=" $arg" ;;
    -h | --help) usage && exit 0 ;;
    *) usage >&2 && exit 2 ;;
  esac
done
checks=${checks:- shell format}

# The checkout it is run in, which may not be the one holding this script
cd "$(git rev-parse --show-toplevel)"

failed=0

# Through a file, as a failure inside <(...) would be ignored
list=$(mktemp)
trap 'rm -f "$list"' EXIT
git ls-files -z --cached --others --exclude-standard >"$list"
files=()
while IFS= read -r -d '' f; do
  if [ -f "$f" ] && [ ! -L "$f" ]; then files+=("$f"); fi
done <"$list"

check_shell() {
  local f shell_files=()
  for f in "${files[@]}"; do
    case "$(head -n 1 "$f" | LC_ALL=C tr -d '\0')" in
      '#!'*bash*) bash -n "$f" || failed=1 ;;
      '#!/bin/sh'* | '#!/usr/bin/env sh'*) sh -n "$f" || failed=1 ;;
      *) continue ;;
    esac
    shell_files+=("$f")
  done
  echo "Syntax checked ${#shell_files[@]} shell scripts"
  [ ${#shell_files[@]} -gt 0 ] || return 0

  # CI has to run every check. Elsewhere, a missing tool is only reported.
  if ! command -v shellcheck >/dev/null; then
    echo "Not run: shellcheck is not installed"
    [ -z "$CI" ] || failed=1
    return 0
  fi
  shellcheck "${shell_files[@]}" || failed=1
  echo "Ran shellcheck on ${#shell_files[@]} scripts"
}

# Agents and GUI clients may not have node on PATH, so fall back to the newest
# one that nvm has
find_node() {
  local newest
  command -v node >/dev/null && return
  newest=$(
    for f in "$HOME"/{.nvm,.local/share/nvm}/{versions/node/,}v*/bin/node; do
      [ ! -x "$f" ] || printf '%s\t%s\n' "$(basename "${f%/bin/node}")" "$f"
    done | sort -V | tail -n 1 | cut -f 2
  )
  [ -z "$newest" ] || PATH="$PATH:${newest%/node}"
}

check_format() {
  local prettier=test/node_modules/.bin/prettier main_checkout
  if [ ! -x "$prettier" ]; then
    # A new worktree has no packages, so use those of the main checkout
    main_checkout=$(git rev-parse --path-format=absolute --git-common-dir)
    prettier=${main_checkout%/.git}/$prettier
  fi
  if [ ! -x "$prettier" ]; then
    echo "prettier not found. Run: make setup"
    failed=1
    return 0
  fi
  find_node
  "$prettier" --ignore-unknown "$([ -n "$fix" ] && echo --write ||
    echo --check)" --log-level warn "${files[@]}" || failed=1
  echo "Ran Prettier"
}

for check in $checks; do "check_$check"; done

if [ "$failed" -ne 0 ]; then
  echo "Lint FAILED"
  exit 1
fi
echo "Lint passed"
