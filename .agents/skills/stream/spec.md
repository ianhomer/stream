# Spec work

What to do with a spec, once [Spec first](SKILL.md#spec-first) says which of
these applies. A step here is one of the
[stream skill's steps](SKILL.md#steps).

## Check that a spec is ready

Review it as [Is a spec ready](ready.md) says, each time the user asks, then:

- **Asked whether it's ready:** report the verdict and the gaps, and offer to
  put them right. It's a question, so change nothing.
- **Asked to get it ready:** ask the user the questions it raises, and those
  that its prerequisites list. Then [write the spec](#write-the-spec), giving
  `implement-change` the gaps, the fixes and their answers.

  Offer a separate PR for a prerequisite that's a change elsewhere. If there's
  nothing to put right in the spec, report that instead of opening a PR.

## Write the spec

Before a spec's work starts, its work items run `W1` onwards, in the order to do
them, unless the repository's guide says otherwise. If they don't, that's
something to put right: have `implement-change` renumber them and any mention of
their IDs.

1. Run step 1 for the spec only. Tell `implement-change` to:
   - build none of it
   - follow the repository's guide to specs
   - list what's still open as prerequisites, not guess the answers
2. Review the PR's version as [Is a spec ready](ready.md) says. If you reviewed
   the spec before this change, cover only what changed.

   If it finds gaps, ask the user the questions it raises. Then run step 1 again
   as a follow-up, to write in the clear fixes and their answers, and list any
   question still open as a prerequisite.

   Where a fix to an `active` spec asks for something that isn't met yet, and
   the user agrees, have that follow-up record it as a gap too, in this same PR.
   Use the format under [Record a gap](#record-a-gap).

   A spec whose work has started takes no prerequisites, whatever step 1 says,
   unless the repository's guide says otherwise. Before `implement-change`
   writes a gap's fix into one, here or when asked to get it ready, ask the user
   about that gap and the fix. Leave what they haven't settled as it is, and
   report it.
3. Take its PR through the other steps, like any other.
4. Report what the user needs to settle. Say that merging the PR agrees the
   spec, once no prerequisites are left.

If a later answer or finding changes what the spec asks for, review that part
again before you say that nothing is left to settle.

Don't start building until the spec is agreed.

## Build a spec

A spec is agreed once the version on the default branch has no prerequisites
left, unless the repository's guide says otherwise. If it isn't agreed, say
what's left and don't build it, unless the user chooses to go without.

Take the work it lists as not done, or the part asked for, one item at a time,
in sequence. Each item is its own change and PR, through all the steps before
the next starts. With the first, have `implement-change` mark the spec as
started, as the repository's guide says.

Each item's PR marks its own item as done, in the format that the repository's
guide sets. It changes nothing else in the work list, unless it also
[makes the spec active](#make-a-spec-active). Whether the next item can start
before that PR merges depends on the list:

- **Done items stay, with a blank line between items:** don't wait for the
  merge, as the PRs don't conflict over the list.
  - If the next item needs an earlier unmerged one, stack it on that PR. Give
    `implement-change` the PR's number and branch.
  - If not, branch it from the default branch.
  - Take the default branch into a later PR only where the two conflict, such as
    over other files.
- **Done items are removed, or items are on touching lines:** PRs side by side
  would conflict. Branch each item from the default branch, once the PR before
  has merged. Until then, report that the next item waits for that merge.

## Make a spec active

Make a spec `active` once all its work is done and its requirements are met, as
the repository's guide says. That may mean removing its work list and changing
its status. The user may call this closing the spec.

- **The user drops an item:** it counts as done, unless the guide says
  otherwise. Tell `implement-change` which, and how to change any requirement
  that only it would have met. If the user hasn't said how, ask.
- **A requirement isn't met, though the work is done:** ask the user whether to
  add a work item or change the requirement.

Until the user has answered, leave the spec `wip`.

Making it `active` edits the whole list, so it conflicts with any item's PR
still open:

- **Every other item is done on the default branch, or dropped:** have the last
  item's PR make the spec `active` too. The guide must allow that, and the
  requirements must be met.
- **If not:** do it in a small change of its own, from the default branch, once
  every item's PR has merged. Never stack it on an item's PR.

Your run may end before the spec is `active`. If so, say in your report on the
last item that it still needs that once every item's PR has merged.

Also say how to ask for it: "make the `<name>` spec active". Name any dropped
items, as in "make the `<name>` spec active, dropping W3".

## Record a gap

A gap is something that an `active` spec needs and doesn't yet have, found after
it was thought met. Record one only where the user asks for it or agrees to it.
If the spec is `wip`, add a work item instead. Ask if it isn't clear which spec.

Run step 1 for the spec only, and take its PR through the other steps. Tell
`implement-change` to build none of it, and what isn't met. Tell it to add or
reword a requirement where none says it.

The repository's guide sets the format. Where it has none, give this one:

- a `## Gap` section at the bottom of the spec
- one unticked task for each gap, `- [ ] **G1 Short name:** what isn't met.`,
  with a blank line between them
- a new gap takes the next number, and none is reused, so check the file's git
  history

## Close gaps

"close gaps on `<spec>`" takes every unticked gap in that spec, in list order.
"close gap G1" takes that one. Go by the spec on the default branch on `origin`.

- **No spec named:** take the one `active` spec with an unticked gap of that ID.
  Ask if there's more than one, or none. Guardrails have IDs like `G1` too, but
  aren't gaps.
- **Only in an open PR:** the gap isn't agreed until that merges. Say so, and
  build nothing for it.

Each gap is its own change and PR, through all the steps before the next starts.
Don't wait for a merge between them, unless the guide's format would make their
PRs conflict. If a gap needs an earlier unmerged one, stack it on that PR.

Each PR ticks its own gap and changes nothing else in the list, unless the guide
says otherwise. If the user drops a gap, ask how to change the requirement that
it's about, unless they've said. Then have `implement-change` tick it, say that
it was dropped and change the requirement.

Remove the `Gap` section once every gap is ticked, as the guide says. Without a
guide:

- **Every other gap is ticked on the default branch:** have the last gap's PR
  remove it.
- **If not:** remove it in a small change of its own, from the default branch,
  once every gap's PR has merged. If your run ends before then, say that it's
  left to do, and how to ask: "close gaps on `<spec>`".

Asked to close the gaps of a spec that has none unticked, make that small change
if the section is still there. Otherwise say that there are none.
