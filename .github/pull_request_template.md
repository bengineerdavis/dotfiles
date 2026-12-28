<!--
Length is not a problem here. PR descriptions are read by someone deciding
whether to merge several commits at once, who was not in your session and
cannot see what you ruled out. Commit messages are sized to the change;
descriptions are sized to what the reviewer needs.

Delete any heading that does not apply. An empty PR body is not acceptable.
-->

## What this changes

## Why it is shaped this way

<!-- The reasoning a reviewer would otherwise have to reconstruct. If a design
     decision took you an hour, it takes them an hour unless you write it down. -->

## What was verified

<!-- Not "tests pass" — the suite passed before this change too. Which tests,
     which mutations were tried, and which of them were caught. -->

## Test evidence

<!-- Required when tests changed. One line per new or changed test: the
     mutation tried and the test that went red. The commit trailers carry the
     same record (`Mutation:` and `Failing-test:`, or `Mutation: none —
     <reason>` for a pure refactor). Delete this section if no test changed. -->

## What was deliberately left out

<!-- Scope a reviewer has to guess at is scope they will relitigate. -->

## Why this needs review

<!-- Which AGENTS.md § Merge gates clause it failed, if any. A PR that could
     have self-merged should say so. -->
