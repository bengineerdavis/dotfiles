### Fixed

- The pre-push branch-sync check now refuses a branch whose merge with `main`
  would leave duplicate backlog task ids. Git called that merge clean, but two
  task files sharing an id hide one from every view — as happened when a new
  branch and `main` both allocated DOT-402. The check inspects the simulated
  merged tree and names both files before the push lands.
