"""The size of the instructions each case of a skill loads, written to
docs/context-sizes.md."""

import argparse
import sys
from pathlib import Path

DESCRIPTION = """Rewrite the tables in docs/context-sizes.md from the sizes of
the skill and agent files in the checkout this script is in."""

ROOT = Path(__file__).resolve().parents[2]
DOC = Path("docs/context-sizes.md")
START = "<!-- sizes:start -->"
END = "<!-- sizes:end -->"
BYTES_PER_TOKEN = 4


def skill(name, *pages):
    """The paths of pages in a skill's folder, or in common."""
    return tuple(f".agents/skills/{name}/{page}.md" for page in pages)


def agent(name):
    return (f".claude/agents/{name}.md",)


# What each case loads is worked out by hand, by reading the skills: see
# docs/context-sizes.md for the rules. Keep it in step with them.

STREAM = skill("stream", "SKILL", "review")
CHECK = skill("check", "SKILL") + skill("common", "decisions")
# check mini leaves out work in flight as next says, which reads open
MINI = skill("check", "mini", "next", "open")

IMPLEMENT = (
    agent("change-implementer")
    + skill("implement-change", "SKILL")
    + skill(
        "common",
        "committing",
        "decisions",
        "logging",
        "pr-description",
        "verify",
        "worktrees",
    )
)
REVIEW = (
    agent("pr-reviewer")
    + skill("review-pr", "SKILL")
    + skill("common", "decisions", "logging")
)
ADDRESS = (
    agent("findings-fixer")
    + skill("address-findings", "SKILL")
    + skill(
        "common",
        "acceptance",
        "committing",
        "decisions",
        "logging",
        "others-code",
        "pr-description",
        "pushing",
        "verify",
        "worktrees",
    )
)
BACKFILL = skill("backfill-specs", "SKILL") + skill("common", "decisions")
IN_CHANGE = skill("common", "decision-records", "decisions-in-a-change")

# (skill, case, files). A case is in a repository that keeps no decision
# records, unless it says otherwise.
CASES = (
    ("stream", "Ordinary change", STREAM),
    (
        "stream",
        "Spec work, readiness check included",
        STREAM
        + skill("stream", "spec", "ready")
        + skill("common", "decisions", "spec-first"),
    ),
    (
        "stream",
        '"do 5 mini"',
        STREAM + skill("stream", "picked") + CHECK + MINI,
    ),
    ("stream", "Continue a PR", STREAM + skill("common", "acceptance")),
    ("implement-change", "Ordinary change", IMPLEMENT),
    (
        "implement-change",
        "A repository that asks for a spec first",
        IMPLEMENT + skill("common", "spec-first"),
    ),
    (
        "implement-change",
        "Follow-up to an open PR",
        IMPLEMENT + skill("common", "others-code", "pushing"),
    ),
    (
        "implement-change",
        "Fixing a point from `check`",
        IMPLEMENT + skill("common", "remediation"),
    ),
    (
        "implement-change",
        "Needing exemptions",
        IMPLEMENT + skill("common", "exemptions"),
    ),
    (
        "implement-change",
        "A refused push",
        IMPLEMENT
        + skill("common", "commands", "pushing", "workflow-protection"),
    ),
    ("implement-change", "Records kept", IMPLEMENT + IN_CHANGE),
    (
        "implement-change",
        "Records kept, fixing what one exempts",
        IMPLEMENT + IN_CHANGE + skill("common", "fixed-exemptions"),
    ),
    ("review-pr", "Ordinary review", REVIEW),
    (
        "review-pr",
        "Ordinary re-review",
        REVIEW + skill("review-pr", "re-review"),
    ),
    (
        "review-pr",
        "A PR that changes a guardrail, spec or record",
        REVIEW + skill("common", "pr-description"),
    ),
    (
        "review-pr",
        "A guide breach with no exemption entry",
        REVIEW + skill("review-pr", "exemptions"),
    ),
    (
        "review-pr",
        "A PR that makes an exemption",
        REVIEW
        + skill("review-pr", "exemptions")
        + skill("common", "exemptions"),
    ),
    (
        "review-pr",
        "Records kept",
        REVIEW
        + skill("review-pr", "decision-records")
        + skill("common", "decision-records"),
    ),
    ("address-findings", "Ordinary run", ADDRESS),
    (
        "address-findings",
        "Declining a guide breach",
        ADDRESS + skill("common", "exemptions"),
    ),
    (
        "address-findings",
        "Records kept",
        ADDRESS + IN_CHANGE + skill("address-findings", "decision-records"),
    ),
    ("backfill-specs", "Ordinary run", BACKFILL),
    (
        "backfill-specs",
        "No specs to follow",
        BACKFILL + skill("backfill-specs", "format"),
    ),
    (
        "backfill-specs",
        "Records kept",
        BACKFILL + skill("common", "decision-records"),
    ),
    ("check", "`check open`", CHECK + skill("check", "open")),
    ("check", "`check next`", CHECK + skill("check", "next", "open")),
    ("check", "`check mini`", CHECK + MINI),
    ("check", "`check stream`", CHECK + skill("stream", "healthcheck")),
    (
        "check",
        "Plain `check`",
        CHECK
        + MINI
        + skill(
            "check",
            "alignment",
            "decisions",
            "guardrails",
            "optimise",
            "safety",
            "testing",
            "voice",
        )
        + skill("stream", "healthcheck"),
    ),
    (
        "check",
        "Plain `check`, records kept",
        CHECK
        + MINI
        + skill(
            "check",
            "alignment",
            "decision-records",
            "decisions",
            "guardrails",
            "optimise",
            "safety",
            "testing",
            "voice",
        )
        + skill("common", "decision-records")
        + skill("stream", "healthcheck"),
    ),
)


def markdown_files(root):
    """The Markdown of the skills and agents, as paths from the root."""
    return sorted(
        path.relative_to(root).as_posix()
        for folder, pattern in (
            (".agents/skills", "**/*.md"),
            (".claude/agents", "*.md"),
        )
        for path in (root / folder).glob(pattern)
    )


def tokens(size):
    """An estimate of the tokens in this many bytes."""
    return round(size / BYTES_PER_TOKEN)


def table(headings, rows, numbers):
    """A Markdown table, aligned as rumdl wants. The last `numbers` columns
    are aligned right."""
    text = len(headings) - numbers
    widths = [max(map(len, column)) for column in zip(headings, *rows)]
    rule = [
        "-" * width if index < text else "-" * (width - 1) + ":"
        for index, width in enumerate(widths)
    ]
    lines = []
    for row in (headings, rule, *rows):
        cells = [
            cell.ljust(width) if index < text else cell.rjust(width)
            for index, (cell, width) in enumerate(zip(row, widths))
        ]
        lines.append(f"| {' | '.join(cells)} |")
    return "\n".join(lines)


def amounts(size):
    return (f"{size:,}", f"{tokens(size):,}")


def render(root, cases=CASES):
    """The generated part of the doc."""
    sizes = {
        name: (root / name).stat().st_size for name in markdown_files(root)
    }
    case_rows = [
        (
            f"`{name}`",
            case,
            str(len(set(files))),
            *amounts(sum(sizes[path] for path in set(files))),
        )
        for name, case, files in cases
    ]
    skills = [n for n in sizes if n.startswith(".agents/")]
    agents = [n for n in sizes if n.startswith(".claude/")]
    total_rows = [
        (label, str(len(names)), *amounts(sum(sizes[n] for n in names)))
        for label, names in (
            ("Skill Markdown, in `.agents/skills/`", skills),
            ("Agent definitions, in `.claude/agents/`", agents),
            ("Both", [*skills, *agents]),
        )
    ]
    file_rows = [(f"`{n}`", *amounts(size)) for n, size in sizes.items()]
    return "\n\n".join(
        (
            "## Each case",
            table(
                ("Skill", "Case", "Files", "Bytes", "Tokens (est.)"),
                case_rows,
                3,
            ),
            "## Totals",
            table(("What", "Files", "Bytes", "Tokens (est.)"), total_rows, 3),
            "## Each file",
            table(("File", "Bytes", "Tokens (est.)"), file_rows, 2),
        )
    )


def update(text, generated):
    """The doc with what's between its markers replaced."""
    before, start, rest = text.partition(START)
    _, end, after = rest.partition(END)
    if not start or not end:
        raise ValueError(f"{DOC} needs {START} and then {END}")
    return f"{before}{start}\n\n{generated}\n\n{end}{after}"


def main(argv, root=ROOT, cases=CASES):
    argparse.ArgumentParser(
        prog="context-sizes.py", description=DESCRIPTION
    ).parse_args(argv)
    doc = root / DOC
    try:
        doc.write_text(
            update(doc.read_text(encoding="utf-8"), render(root, cases)),
            encoding="utf-8",
        )
    except (OSError, ValueError) as error:
        print(f"Can't update {DOC}: {error}", file=sys.stderr)
        return 1
    except KeyError as error:
        print(
            f"Can't update {DOC}: {error.args[0]} is listed in a case but "
            "is gone. Update CASES in packages/stream/context_sizes.py",
            file=sys.stderr,
        )
        return 1
    print(f"Updated {DOC}")
    return 0
