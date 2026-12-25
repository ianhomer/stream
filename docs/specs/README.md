# Specs

What we want and why. Write a spec before building something new. This is an
experiment in spec driven development.

Create each agreed spec as `active/<id>.md`, where `<id>` is a short name for
what it covers. Its front matter has:

- `id`: the same as the file name
- `status`: `active`
- `date`: when it was written
- `tags`: words to search by

Then give it these sections, under a title that states the aim:

- **Need:** the problem, and who has it.
- **Requirements:** what must be true, without saying how.
- **Out of scope:** what we don't set out to do.
- **Success:** how we know the need is met.

## Wants

A spec that isn't agreed yet goes in `wants/<id>.md`, with `status: want`. It
has the same front matter and sections, and marks each open question with
`TODO`. It doesn't bind a change, and nothing is built from it. Once agreed,
settle its TODOs, move it to `active/` and set `status: active`.
