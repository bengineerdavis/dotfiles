### Fixed

- The quarantine test harness's identity matcher only accepted classic age keys (`AGE-SECRET-KEY-1...`). age 1.4's post-quantum format (`AGE-SECRET-KEY-PQ-1...`) matched nothing, so every test in the quarantine suite errored on machines running it. Both formats are now accepted.
