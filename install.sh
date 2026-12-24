#!/usr/bin/env bash
# Link the skills and agents of this clone into Claude Code's user config, so
# they are available in every repository. Safe to run again. Never replaces
# anything that is already there.
set -e

repo=$(cd "$(dirname "$0")" && pwd -P)
config=${CLAUDE_CONFIG_DIR:-$HOME/.claude}
skipped=0

link() {
  local source=$1 target
  target=$2/$(basename "$1")
  if [ -L "$target" ] && [ "$(readlink "$target")" = "$source" ]; then
    echo "Already installed: $target"
  elif [ -e "$target" ] || [ -L "$target" ]; then
    echo "Skipped, something else is there: $target" >&2
    skipped=1
  else
    ln -s "$source" "$target"
    echo "Installed: $target"
  fi
}

mkdir -p "$config/skills" "$config/agents"
for skill in "$repo"/.agents/skills/*; do link "$skill" "$config/skills"; done
for agent in "$repo"/.claude/agents/*.md; do link "$agent" "$config/agents"; done

if [ "$skipped" -ne 0 ]; then
  echo "Not everything was installed. Move those aside and run again." >&2
  exit 1
fi
echo "Done. Start a new Claude Code session to pick them up."
