### Added

- Worktrunk `pre-merge` hook runs an aggregate roborev review
  (`review --branch --wait`, high reasoning, medium failure floor) before
  `wt merge` lands a branch on main; a failed review blocks the merge. Skips
  hosts without roborev. Complements the prek commit and pre-push gates
  (PR #229), which do not see the merge step.
