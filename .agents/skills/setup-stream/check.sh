#!/usr/bin/env bash
# Check the rulesets on a repository's default branch. Only reads.
set -e

usage() {
  cat <<'USAGE'
Usage: check.sh [owner/repo]

Check the active rulesets on the default branch of the repository, by default
that of the current directory. Changes nothing.

Exits 0 if all checks pass, 1 if something needs fixing, 2 if it can't check.
USAGE
}

case "$1" in
  -h | --help) usage && exit 0 ;;
esac

repo=$(gh repo view ${1:+"$1"} --json nameWithOwner,defaultBranchRef,url \
  -q '[.nameWithOwner, .defaultBranchRef.name, .url] | @tsv') || exit 2
IFS=$'\t' read -r name branch url <<<"$repo"

# The rules that apply to the branch, from active rulesets only
rules=$(gh api --paginate "repos/$name/rules/branches/$branch" -q '.[] |
  .type,
  (select(.type == "pull_request"
    and .parameters.dismiss_stale_reviews_on_push) | "dismiss_stale"),
  (select(.type == "required_status_checks")
    | .parameters.required_status_checks[] | "check:" + .context)') || exit 2

failed=0

check() {
  local rule=$1 title=$2 fix=$3
  if grep -qxF -e "$rule" <<<"$rules"; then
    echo "OK   $title"
  else
    echo "FIX  $title"
    echo "     $fix"
    failed=1
  fi
}

echo "Rulesets on $branch of $name"
check pull_request "Requires a pull request before merging" \
  "Tick 'Require a pull request before merging'."
check dismiss_stale "Dismisses stale approvals on new commits" \
  "Under the pull request rule, tick 'Dismiss stale pull request approvals \
when new commits are pushed'."
check check:review "Requires the review to be approved" \
  "Tick 'Require status checks to pass' and add the check 'review'."
check required_signatures "Requires signed commits" \
  "Tick 'Require signed commits'."

if [ "$failed" -ne 0 ]; then
  echo "Fix these in an Active ruleset that targets $branch. Create one if there"
  echo "is none, or set it to Active if it is Disabled or Evaluate."
  echo "$url/settings/rules"
fi
exit "$failed"
