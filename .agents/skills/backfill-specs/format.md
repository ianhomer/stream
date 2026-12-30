# Format

For a repository with no guide to specs, and no specs to follow. A spec is in
`<id>.md`, with this front matter:

- `id`: a short title in kebab case that says what it covers, the same as the
  file name
- `status`: `active`
- `date`: today
- `scope`: the paths it applies to
- `tags`: words to search by

Then give it these sections, under a title that states the aim:

- **Need:** the problem, and who has it.
- **Requirements:** what must be true, without saying how, and without IDs. Say
  enough that two people couldn't disagree on whether each is met.
- **Out of scope:** what it doesn't set out to do.
- **Success:** how we know the need is met.
