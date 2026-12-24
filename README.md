# stream
agentic development

## Install

Links the skills and the `pr-reviewer` agent into `~/.claude`, so they are
available in every repository. Run from a clone of this repository on `main`:

```bash
mkdir -p ~/.claude/skills ~/.claude/agents
for skill in "$PWD"/.agents/skills/*; do ln -s "$skill" ~/.claude/skills/; done
ln -s "$PWD"/.claude/agents/pr-reviewer.md ~/.claude/agents/
```

Start a new Claude Code session to pick them up. A `git pull` in the clone
updates them.
