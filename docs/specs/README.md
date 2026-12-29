# Specs

What we want and why. Write a spec before building something new.

Create each agreed spec as `active/<id>.md`, unless it's
[work in progress](#work-in-progress). `<id>` is a short name for what it
covers. Its front matter has:

- `id`: the same as the file name
- `status`: `active`
- `date`: when it was written
- `tags`: words to search by

Then give it these sections, under a title that states the aim, written as
[VOICE.md](../../VOICE.md) says:

- **Need:** the problem, and who has it.
- **Requirements:** what must be true, without saying how.
- **Out of scope:** what we don't set out to do.
- **Success:** how we know the need is met.

## Work in progress

An agreed spec that's only partly met, and that we've prioritised to complete,
goes in `wip/<id>.md`, with `status: wip`. It has the same front matter and
sections, with the work breakdown still to do and no prerequisites.

It binds a change as an active spec does. Move it to `active/` and set
`status: active` once it's met.

## Wants

A spec that isn't started yet goes in `wants/<id>.md`, with `status: want`. It
has the same front matter and sections. It doesn't bind a change.

It ends with two more sections:

- **Prerequisites:** all that has to be done before work on it starts, one
  bullet each, such as a question to settle or a change to make elsewhere. Once
  one is done, write any answer into the spec and remove the bullet.
- **Work breakdown:** the changes that build it, numbered in sequence. Each is
  likely to be one task, and one change to the repository.

It's agreed, and ready to start, once a merged version has no prerequisites
left. Nothing is built from it before then. When work starts, move it to `wip/`
and set `status: wip`.
