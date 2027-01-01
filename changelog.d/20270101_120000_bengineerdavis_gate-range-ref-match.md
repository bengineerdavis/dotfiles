### Fixed

- The pre-push roborev gate (`scripts/check_roborev_open.py`) no longer
  blocks unrelated pushes because of a branch's open range review. A
  `base..tip` ref is now matched by the commits its range contains
  (`git rev-list`), not by prefix-matching its endpoint tokens — the base
  endpoint is routinely a pushed main commit the range never reviewed.
  A root-inclusive range (empty-tree base) enumerates from the tip, so
  pushes of reviewed interior commits still block. Unresolvable endpoints
  fall back to the old prefix matching.
