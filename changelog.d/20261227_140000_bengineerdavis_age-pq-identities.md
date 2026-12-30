### Fixed

- **The quarantine suite passes on age 1.4.0 again.** age 1.4.0 generates a
  post-quantum hybrid identity (`AGE-SECRET-KEY-PQ-1...`) by default, where
  older versions produced the classic X25519 form (`AGE-SECRET-KEY-1...`).
  The quarantine test harness's identity matcher recognised only the classic
  form, so on machines running age 1.4.0 every test in `tests/quarantine`
  errored during setup — the harness's `init` printed an identity the
  matcher could not see — and the pre-push python-matrix gate stayed red on
  those machines. The matcher now accepts both forms, measured against the
  installed age v1.4.0. The quarantine tool itself was never broken; only
  its tests were.
