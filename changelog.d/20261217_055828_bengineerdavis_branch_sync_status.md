### Fixed

- The branch sync's dispatched Tests runs now report a commit status
  (`branch-sync/tests`) on the head SHA. GitHub excludes `workflow_dispatch`
  job checks from a pull request's checks section and required-status
  evaluation, so the previous dispatch reached no PR-visible result; requiring
  `branch-sync/tests` in branch protection gates a merge on the updated head.
  The sync also re-dispatches an up-to-date head that has no executed Tests
  run, so a failed dispatch or a late update is retried, and a manual dispatch
  now requires the `base` input.
