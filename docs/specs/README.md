# Specs

What we want and why, one spec per file.

Agree a spec before building something new, which is a substantial addition or
change to what a user can rely on. A fix, a refactor, docs, or work that fits
within the specs there are needs none. You can ask for one, or go without,
whatever the size.

## Status

A spec's status says where it's up to, and whether it binds a change. Each has
its own folder:

| Status    | Folder     | Meaning                                      | Binds |
| --------- | ---------- | -------------------------------------------- | ----- |
| `want`    | `wants/`   | Not started, whether or not it's ready to be | No    |
| `wip`     | `wip/`     | Started, and only partly met                 | Yes   |
| `active`  | `active/`  | Met                                          | Yes   |
| `retired` | `retired/` | Replaced, or no longer wanted                | No    |

A new spec starts as a [want](#wants). When its status changes, move it to the
matching folder.

## Finding specs

To find the specs that cover a part of the repository, look for those whose
`scope` matches its path. The ones in `wip/` and `active/` bind a change to it.

## Format

A spec is in `<id>.md`. Its front matter has:

- `id`: a short title in kebab case that says what it covers, the same as the
  file name. It's best left as it is, but can change where there's a need.
- `status`: as [above](#status), to match its folder
- `date`: when it was written
- `scope`: the paths it applies to
- `tags`: words to search by

Then give it these sections, under a title that states the aim, written as
[VOICE.md](../../VOICE.md) says:

- **Need:** the problem, and who has it.
- **Requirements:** what must be true, without saying how. They have no IDs, so
  name the spec and quote the requirement.
- **Out of scope:** what we don't set out to do.
- **Success:** how we know the need is met.

## Wants

A want ends with two more sections:

- **Prerequisites:** all that has to be done before work on it starts, one
  bullet each, such as a question to settle or a change to make elsewhere. Once
  one is done, write any answer into the spec and remove the bullet. When none
  are left, write "None."
- **Work:** the changes that build it, listed in the order to do them, each with
  its own [ID](#work-item-ids). Each is likely to be one task, and one change to
  the repository.

It's agreed, and ready to start, once a merged version has both sections and no
prerequisites left. Nothing is built from it before then.

Ask whether a spec is ready to have it reviewed for gaps that nobody has listed.
In a want, settle each in the spec, or list it as a prerequisite until it's
settled. In a `wip` or `active` spec, you're asked about each one, and the spec
stays as it is until you settle it.

## Work item IDs

Give each work item an ID, `W1`, `W2`, `W3` and so on, in a bulleted list, not a
numbered one:

```markdown
- **W1 Short name:** what the change does.
```

An ID is unique within its file, and doesn't change. The item's details can, but
not its general purpose: for a different purpose, add a new item.

A new item takes the next number, wherever it goes in the list. Never reuse an
ID, even once its item is removed. The highest one used may no longer be in the
file, so check the file's git history, from before any move too.

## Work in progress

When work on a want starts, make it `wip` and remove its Prerequisites section.
Its Work section lists what's still to do, so remove each item in the change
that completes it. Once the spec is met, remove the section and make it
`active`.

## Retired

A retired spec is kept to read. Under its title, say what replaced it, or why it
was dropped.
