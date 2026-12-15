### Changed

- **`update.sh full` upgrade runs no longer pause to re-approve ollama
  model re-pulls** (`playbook.yaml`). An explicit upgrade IS the approval;
  the `pause` now fires only on a bare `attachments` run. `report` and
  `skip` policies keep their never-auto-download contract on every run.
