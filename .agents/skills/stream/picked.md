# Do picked changes

"do 5 mini", "do 2 next", "do 3 optimise" or "do 3 safety" asks for changes
picked from the `check` skill's `mini`, `next`, `optimise` or `safety`. "do 5"
or "do 3", with no check named, asks for changes picked from every check. The
number is how many changes to do, each taken to a PR that's ready for approval,
not how many to list.

It's work inside what's already agreed, so that the user has no decision to make
before reviewing it.

With no number, do five `mini`, one `next`, five `optimise` or five `safety`.

1. **Find them** by running the `check` skill with `mini`, `next`, `optimise` or
   `safety`, taking the most serious points of `safety` first.

   With no check named, run a plain `check`. Ask for all of its points, not only
   the [top five](../check/SKILL.md#how-many). Pool the points that have a
   [priority](../check/SKILL.md#priority), which are those that suggest a
   change, from every check it runs.

   Take every `P1` before any `P2`, and every `P2` before any `P3`, whichever
   check raised it. Within a priority, keep the order that the report lists them
   in.

   The number is for all the checks together, not for each. Points that ask for
   the same change count once.

2. **Keep only those that need no decision.** A change qualifies where the
   repository's guardrails, agreed specs and
   [decisions that bind](../common/decisions.md) already allow it, and it needs
   none of these:

   - a choice between reasonable options that they don't settle
   - a new or changed guardrail or spec
   - a decision record added or ended, even one for an exemption that the change
     fixes
   - any other change to a decision record, apart from correcting, in the
     repository's way, facts that the change makes untrue
   - an exemption, a
     [declined finding](../common/acceptance.md#declined-findings) or anything
     else that the user has to ask for
   - a change to a setting, such as on GitHub
   - anything that a spec or decision not yet agreed would settle

   Recording progress in an agreed spec isn't changing it. Progress is what the
   repository's spec guide has a change record as done or started. Examples are
   ticking a work item or gap, and marking a ready spec as started.

   Changing what a spec asks for is still changing it. That includes its
   requirements or scope, and adding or rewording a work item or gap. Dropping
   work, and anything else that needs the user's choice, isn't recording
   progress.

   If in doubt, it doesn't qualify. Where fewer qualify than were asked for, ask
   the check for more candidates, once any pooled points are used up.

   Never widen what qualifies to reach the number. Say if you end up short.

   A pull request can be read before anyone has acted on what it shows.

   A `safety` change is one picked from `safety`. With no check named, it's also
   one that fixes a vulnerability, security risk, unsafe practice or exposed
   secret, whichever check raised it. For a `safety` change, these don't qualify
   either:

   - a secret, as the user has to revoke or replace it first
   - a vulnerability that someone else could use, unless the user says the
     repository is private, as when to disclose it is their decision

   In the branch name, commits and pull request of a `safety` change, say what's
   made safer. Leave out a secret's value and how to exploit what was there.
   Don't name the points that were passed over.

   No branch name, commit or pull request from "do N" names a passed over
   security point, `safety` or not. That means one about a vulnerability,
   security risk, unsafe practice or exposed secret.

   With every change, give this rule, and for a `safety` change those above, to
   `implement-change` and `address-findings`. Neither sees this conversation,
   and `address-findings` can also edit the PR and reply on it.

   Give them the limit on decision records too, as the [steps](SKILL.md#steps)
   set out.

   Where the repository
   [keeps decision records](../common/decisions.md#when-this-applies), also ask
   `implement-change` for one short line in the PR's description. It says only
   that this is a picked change, so it adds or ends no decision record unless
   the user asks. A later session has nothing else to show the limit.

3. **Take them through the [steps](SKILL.md#steps)**, one PR at a time. Give
   each change its own PR, and let only tiny ones share, as
   [One change, one PR](../implement-change/SKILL.md#one-change-one-pr) says.
   The number still counts changes, not PRs.

   Where two depend on each other or change the same lines, do one and pick
   another. If one turns out to need a decision, stop work on it, open no PR for
   it, and pick another.
4. **Keep questions**, such as about a finding, until every change has had its
   turn, then ask them together.
5. **Report** each PR, and what was passed over and why, so that the user can
   decide on it.
