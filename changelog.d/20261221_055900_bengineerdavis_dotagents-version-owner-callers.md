### Fixed

- Every executable spelling of the dotagents package now answers to the mise
  pin. `skill-trust resolve` fetches its own inventory through the pinned
  binary instead of `npx @sentry/dotagents@latest`, the pii-redactor shim's
  error message points at the pinned binary instead of an unpinned npx, and
  the version-owner test discovers callers by scanning the payload, tools,
  and scripts rather than trusting a three-file list — an unversioned or
  `@latest` spelling in a new file now fails the suite (DOT-486).
