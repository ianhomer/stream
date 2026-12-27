# Specs

What we want and why. Write a spec before building something new. This is an
experiment in spec driven development.

Create each agreed spec as `active/<id>.md`, unless it is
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

An agreed spec that is only partly met, and that we have prioritised to
complete, goes in `wip/<id>.md`, with `status: wip`. It has the same front
matter and sections, and no open questions. It binds a change as an active spec
does. Move it to `active/` and set `status: active` once it is met.

## Wants

A spec that isn't agreed yet goes in `wants/<id>.md`, with `status: want`. It
has the same front matter and sections. It doesn't bind a change, and nothing is
built from it.

List its open questions in a last section headed `# TODOs`, one bullet each.
When a question is settled, write the answer into the spec and remove the
bullet. Once none are left and the spec is agreed, remove the section, move it
to `active/` and set `status: active`.
