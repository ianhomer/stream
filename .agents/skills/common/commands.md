# Commands for the user

In a command you ask the user to run, write a path in their home directory with
`~`, such as `cd ~/<path>`, not `/Users/<username>/...` or
`/home/<username>/...`. It is shorter, and keeps their username out of PRs and
replies. A shell doesn't expand `~` inside quotes, so leave it outside them.
