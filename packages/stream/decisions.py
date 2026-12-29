"""Checks this repository's decision records, which docs/decisions/README.md
describes."""

import re
from datetime import date
from pathlib import PurePosixPath

FOLDER = PurePosixPath("docs/decisions")
ARCHIVE = FOLDER / "archive"
# Each status, and the folder that its records are in
STATUSES = {
    "proposed": FOLDER,
    "accepted": FOLDER,
    "superseded": ARCHIVE,
    "deprecated": ARCHIVE,
    "declined": ARCHIVE,
    "not-needed": ARCHIVE,
}
REQUIRED = ("id", "status", "date", "scope", "tags")
OPTIONAL = ("supersedes",)

FILE_NAME = re.compile(r"(STR\d{3})-[^/]+\.md")
KEY = re.compile(r"([\w-]+):(?:\s+(.*))?")
ITEM = re.compile(r"\s*-\s+(.*)")
QUOTED = re.compile(r"\"([^\"\\]*)\"|'([^']*)'")
# YAML gives these a meaning of their own, so a value with one needs quotes
SPECIAL = re.compile(r"[-?:,\[\]{}#&*!|>'\"%@`]|.*(?::\s|\s#|:$)")


def is_record(name):
    path = PurePosixPath(name)
    return (
        path.is_relative_to(FOLDER)
        and path.suffix == ".md"
        and path.name != "README.md"
    )


def scalar(text):
    """The value of one piece of YAML text. Raises ValueError if it isn't one."""
    quoted = QUOTED.fullmatch(text)
    if quoted:
        return quoted[1] if quoted[1] is not None else quoted[2]
    if not text or SPECIAL.match(text):
        raise ValueError(f"can't read the value {text!r}. Put it in quotes")
    return text


def front_matter(text):
    """The front matter of a page, as strings and lists of strings.

    Reads only the YAML that records use, and raises ValueError for the rest.
    """
    lines = text.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError("no front matter between two lines of ---")
    found = {}
    # The list that the next items go in, if any
    items = None
    for line in lines[1 : lines.index("---", 1)]:
        line = line.rstrip()
        if not line:
            continue
        item = ITEM.fullmatch(line)
        if item and items is not None:
            items.append(scalar(item[1]))
            continue
        key = KEY.fullmatch(line)
        if not key:
            raise ValueError(f"can't read the front matter line {line!r}")
        name, value = key[1], key[2]
        if name in found:
            raise ValueError(f"{name} is there twice. Remove one")
        items = None
        if not value:
            items = found[name] = []
        elif value.startswith("[") and value.endswith("]"):
            inside = value[1:-1].strip()
            found[name] = (
                [scalar(part.strip()) for part in inside.split(",")]
                if inside
                else []
            )
        else:
            found[name] = scalar(value)
    return found


def is_date(value):
    try:
        # Python 3.11 also reads other forms, such as 20261224
        return date.fromisoformat(value).isoformat() == value
    except (TypeError, ValueError):
        return False


def matches(pattern, files):
    """Whether a scope path names any of the files, or a folder of them."""
    parts = {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*", "?": "[^/]"}
    regex = "".join(
        parts.get(part, re.escape(part))
        for part in re.split(r"(\*\*/|\*\*|\*|\?)", pattern.rstrip("/"))
    )
    whole = re.compile(f"{regex}(?:/.*)?")
    return any(whole.fullmatch(name) for name in files)


def problems(name, fields, ids, names):
    """What's wrong with one record, given its front matter."""
    path = PurePosixPath(name)
    found = [
        f"no {key} in the front matter. Add it"
        for key in REQUIRED
        if key not in fields
    ]
    found += [
        f"unknown front matter key {key}. Remove or correct it"
        for key in fields
        if key not in REQUIRED + OPTIONAL
    ]

    named = FILE_NAME.fullmatch(path.name)
    if named and "id" in fields and fields["id"] != named[1]:
        found.append(f"id is {fields['id']}, but the file name says {named[1]}")

    if "status" in fields:
        status = fields["status"]
        if not isinstance(status, str) or status not in STATUSES:
            found.append(
                f"status is {status}. Use one of {', '.join(STATUSES)}"
            )
        elif path.parent != STATUSES[status]:
            found.append(f"status is {status}. Move it to {STATUSES[status]}/")

    if "date" in fields and not is_date(fields["date"]):
        found.append(f"date is {fields['date']}. Write it as YYYY-MM-DD")

    for key in ("scope", "tags"):
        if key in fields and not (
            fields[key] and isinstance(fields[key], list)
        ):
            found.append(f"{key} isn't a list with a value in it. Give it one")

    if "supersedes" in fields:
        others = fields["supersedes"]
        if not others:
            found.append("supersedes is empty. Name a record or remove it")
        for other in [others] if isinstance(others, str) else others:
            if other not in ids or (named and other == named[1]):
                found.append(f"supersedes {other}, which isn't another record")

    # Only an accepted record binds, so an old one may name what has gone
    if fields.get("status") == "accepted" and isinstance(
        fields.get("scope"), list
    ):
        found += [
            f"scope {pattern} matches no file. Correct or remove it"
            for pattern in fields["scope"]
            if not matches(pattern, names)
        ]
    return found


def check(root, files, tracked):
    """Print what's wrong with the records. True if nothing is.

    Records are read from files. A scope may match any tracked name, links
    included.
    """
    records = [name for name in files if is_record(name)]
    by_id = {}
    found = []
    for name in records:
        named = FILE_NAME.fullmatch(PurePosixPath(name).name)
        if named:
            by_id.setdefault(named[1], []).append(name)
        else:
            found.append((name, "not named STR<nnn>-<title>.md. Rename it"))
    for number, names in by_id.items():
        for name in names[1:]:
            found.append(
                (name, f"{names[0]} has the ID {number} too. Renumber one")
            )
    for name in records:
        try:
            fields = front_matter((root / name).read_text(encoding="utf-8"))
        except ValueError as error:
            found.append((name, str(error)))
            continue
        found += [(name, p) for p in problems(name, fields, by_id, tracked)]
    for name, problem in sorted(found):
        print(f"{name}: {problem}", flush=True)
    print(f"Checked {len(records)} decision records", flush=True)
    return not found
