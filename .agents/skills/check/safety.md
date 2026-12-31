# Safety

Is the repository free of security vulnerabilities, security risks and unsafe
practices? Judge the whole repository, not only the recent changes, whether or
not its guardrails ask for it.

## Steps

1. **Read what the repository does and who can reach it:** its README,
   `AGENTS.md` and, where it has them, its guardrails and decisions. Note which
   input comes from outside, and what the code, CI and agents may do with it.
2. **Search all tracked files** of
   [the default branch](SKILL.md#the-default-branch) for:
   - **secrets:** keys, tokens, passwords and other credentials, in files and in
     Git history
   - **vulnerabilities:**
     - injection into a shell, query, path or page
     - missing or weak authentication or authorisation
     - unsafe deserialisation
     - broken or home-made cryptography, and TLS checks turned off
   - **dependencies:** ones that aren't pinned, are fetched and run unchecked or
     have a known vulnerability
   - **CI and deployment:**
     - wide permissions
     - unreviewed code that can read secrets
     - untrusted text put into a script
     - open network access
     - containers that run as root
   - **agents:** wide tool permissions, instructions taken from untrusted
     content, and destructive or outward actions that nothing asks the user
     about
   - **unsafe practices:** such as secrets or personal data in logs, errors that
     are swallowed where they guard something and deletes of unchecked paths
3. **Confirm each one** by reading the code around it: where the input comes
   from, and whether something already stops it. Where you can't tell, say so,
   and report it as a `TIP`.

   Confirm a secret without its line being output: read only the lines around
   it. Where they may hold a secret too, or don't settle it, report it as
   unconfirmed, for the user to check.

For known vulnerabilities, don't run an audit tool, as it loads the repository's
config. Look up public advisories, sending only the name and version of a public
package. Where you can't, say that they're `NOT CHECKED`.

## Secrets

Never print the value of a secret, or part of it, in the report or anywhere
else. Search so that only the file and line, or the commit, come out, never the
text that matched, such as with:

- `git grep -nI <pattern> origin/<default> -- | cut -d: -f2,3`
- `git grep -nI <pattern> -- | cut -d: -f1,2`, where you judge the checkout, as
  there's no ref in the output
- `git log --all --no-textconv --format=%h -G<pattern>`

Say what kind of secret it is and where. Don't try it to see whether it works.

A committed secret is exposed even once it's deleted. Its fix is for the user to
revoke or replace it, and then to remove it from the files.

## Report

A vulnerability, an exposed secret or an unsafe practice with a likely harm is a
`FIX`, and hardening that's worth doing is a `TIP`. List the most serious first.

For each, give the risk, who could use it and how much harm it would do, with
`file:line`, and the fix. Don't write out a working exploit.

`OK` means that nothing was found by reading, not that the repository is secure.
Say so, and what you didn't check.
