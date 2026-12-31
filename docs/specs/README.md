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
| `active`  | `active/`  | Met, apart from its [gaps](#gaps)            | Yes   |

A new spec starts as a [want](#wants). One for what's already built can start as
`active`, and is agreed by approving its pull request. When a spec's status
changes, move it to the matching folder.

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

An `active` spec may end with one more, for its [gaps](#gaps).

## Wants

A want ends with two more sections:

- **Prerequisites:** all that has to be done before work on it starts, one
  bullet each, such as a question to settle or a change to make elsewhere. Once
  one is done, write any answer into the spec and remove the bullet. When none
  are left, write "None."
- **Work:** the changes that build it, as a [task list](#work-items) in the
  order to do them. Each is likely to be one task, and one change to the
  repository.

It's agreed, and ready to start, once a merged version has both sections and no
prerequisites left. Nothing is built from it before then.

Ask whether a spec is ready to have it reviewed for gaps that nobody has listed.
In a want, settle each in the spec, or list it as a prerequisite until it's
settled. In a `wip` or `active` spec, you're asked about each one, and the spec
stays as it is until you settle it.

## Work items

List work items as unticked tasks, with a blank line between them:

```markdown
- [ ] **W1 Short name:** what the change does.

- [ ] **W2 Short name:** what the change does.
```

The change that completes an item ticks its box, `- [x]`, and changes nothing
else in the list. With the blank lines, that lets PRs built side by side merge
without a conflict.

The exception is a change that also
[makes the spec active](#making-a-spec-active), which removes the whole list.
Ticked items stay until then.

### Work item IDs

Give each work item an ID, `W1`, `W2`, `W3` and so on, unique within its file.

In a want, nothing is built from the items yet. Number them in list order, which
is the order to do them. When you add, remove or reorder items, renumber them,
and update any mention of their IDs.

Once work starts and the spec is `wip`, an ID doesn't change. The item's details
can, but not its general purpose: for a different purpose, add a new item.

A new item takes the next number, wherever it goes in the list. Never reuse an
ID, even once its item is removed. Some specs have had items removed, so check
the file's git history since it first became `wip` for the highest, from before
any move too.

## Work in progress

When work on a want starts, make it `wip` and remove its Prerequisites section.
[Tick each item](#work-items) in the change that completes it.

### Making a spec active

A spec can be made `active` once all its work is done and its requirements are
met. If a requirement isn't met once the work is done, the spec stays `wip`
until you add a work item or change the requirement.

An item that you drop counts as done, and the change that makes the spec
`active` says that you dropped it. The same change removes or rewords any
requirement that only that item would have met. You choose how, and until then
the spec stays `wip`.

Making it `active` removes the whole Work section, ticked items included. That
would conflict with any item's change still open, so when to do it depends on
the other items:

- **All done on the default branch, or dropped:** the change that completes the
  last item can also make the spec `active`. Its requirements must be met.
- **Any still open:** make it `active` in a small change of its own, from the
  default branch, once every item's change has merged. Never stack it on an
  item's change.

## Gaps

A gap is something that an `active` spec needs and doesn't yet have, found after
we thought it was met. In a `wip` spec, add a [work item](#work-items) instead.

List gaps in a section headed `## Gap`, at the bottom of the spec, as unticked
tasks with a blank line between them:

```markdown
## Gap

- [ ] **G1 Short name:** what isn't met yet.

- [ ] **G2 Short name:** what isn't met yet.
```

- Add a gap only where the user asks for it or agrees to it. Merging its pull
  request agrees it.
- What a gap asks for is in the requirements. Where none says it, the change
  that records the gap adds or rewords one.
- The spec stays `active` and binds. Leaving a recorded gap unmet isn't against
  it.
- The change that closes a gap ticks its box, `- [x]`, and changes nothing else
  in the list.
- A gap that the user drops is ticked too. The same change says that it was
  dropped, and removes or rewords the requirement as the user chooses.

The section is removed once every gap is ticked:

- **All others ticked on the default branch:** the change that closes the last
  gap removes it.
- **Any still open:** remove it in a small change of its own, from the default
  branch, once every gap's change has merged.

### Gap IDs

Give each gap an ID, `G1`, `G2`, `G3` and so on, unique within its file. It
follows the rules for a [`wip` work item's ID](#work-item-ids): it doesn't
change, a new gap takes the next number, and none is reused. As the section can
be removed, check the file's git history for the highest.

[Guardrails](../../GUARDRAILS.md) are numbered `G1` onwards too, so write "gap
G1", and name its spec.

## Removing a spec

A spec that's replaced, or no longer wanted, can be removed. The change that
removes it says why.
