<!-- managed by agentic-project-template -->
# Branch synchronization

Reusable owner: `bengineerdavis/agentic-project-template`, APT-32. This file
records the decentralized Git and GitHub behavior adopted here.

Start new work from current `main`; update open PR branches frequently. The
local rule uses ordinary Git. The optional scheduled adapter is GitHub-specific.
No part requires `redge`.

## New worktrees

`wt switch --create <task-id-slug>` invokes the blocking `pre-switch` hook.
The helper finds the `main` worktree, fetches `origin/main`, and fast-forwards
local `main` before Worktrunk creates the branch. A dirty, diverged, or missing
`main` checkout stops creation. Existing task worktrees are left alone; stacked
branches keep their parent. The source worktree may contain in-progress work.

Use `wt switch --create <child> --base <parent>` only for a real dependency.
Keep each PR to one outcome. A base update changes the PR's ancestry, not its
intended functional diff; it does not reduce a large feature.

## The GitHub adapter

`.github/workflows/branch-sync.yml` runs after pushes to `main` and every 15
minutes. GitHub schedules are best effort, so the push trigger supplies the
immediate pulse.

Enable Settings → Pull Requests → **Always suggest updating pull request
branches** before enabling the workflow. Scheduled and push-triggered runs
perform native clean merges. A manual **dry_run: true** run reports without
changing PRs. No PR is merged into `main` by this workflow.

The pulse uses the repository's default branch, GitHub's compare endpoint, and
`PUT /pulls/{number}/update-branch` with the listed head SHA. GitHub rejects an
update if that head moved concurrently. Conflicts or API errors make the run
fail; other eligible PRs are still processed.

The adapter handles only same-repository PRs targeting the default branch.
Fork PRs and stacked PRs are reported without an update. A stacked branch must
be reconciled with its parent explicitly. There is no automatic rebase,
force-push, or PR code execution.

After an update the sync dispatches `tests.yml` through `workflow_dispatch` at
the new head, and re-dispatches an up-to-date head that has no executed Tests
run. GitHub excludes checks from `workflow_dispatch` runs from the pull
request's checks section and required-status evaluation, so the dispatched run
reports its result as a commit status with context `branch-sync/tests` on the
head SHA. Require that context in branch protection to block merges until the
updated head passes.

## Other forges

The fresh-base helper is portable Git behavior. The scheduled workflow is not:
GitHub's `allow_update_branch` setting and update-branch endpoint have no Git
standard equivalent. Gitea, GitLab, and other forges need a separately verified
adapter. Do not present the GitHub workflow as portable across them.

Repository settings are not stamped by Copier. On GitHub, bootstrap them with:

```sh
gh api -X PATCH repos/OWNER/REPO -f allow_update_branch=true
```

A future centralized coordinator may provide more scheduling and stack-aware
updates, but removing it must leave these repository-local mechanisms usable.

## The pre-push check

`scripts/check-branch-sync.py` runs as the `branch-sync` prek hook at
`pre-push`. It does three things:

1. Fast-forwards the local `main` checkout to `origin/main`.
2. Simulates merging `main` into the branch being pushed, using
   `git merge-tree --write-tree` (git 2.38+).
3. Checks the merged tree for duplicate backlog task ids across
   `backlog/tasks`, `backlog/completed` and `backlog/archive/tasks`.

The merge simulation runs against the object database. It never touches the
working tree or the index, so a conflict does not leave residue that nobody
reviewed.

A clean, duplicate-free simulation passes silently. A conflict stops the push
and names the conflicting paths:

```text
branch sync: main needs to be resolved with feature before it can merge.
Conflicting paths:
  shared.txt
```

**Duplicate task ids also stop the push.** Git merges textually cleanly when
two branches each add a task with the same id, but the merged queue then has
two files claiming one id: backlog-py keeps the newer file and warns
`Duplicate task id`, so the other task disappears from every view. The check
reads the merged tree (not the working tree), takes each task's id from
frontmatter `id:` or the file name, and fails with both paths:

```text
branch sync: origin/main merges cleanly into feature, but the merged tree has
duplicate task ids. One file of each pair is shadowed and disappears from every
view:
  DOT-402:
    backlog/tasks/dot-402 - Add-a-contextual-resume-OpenCode-command.md
    backlog/tasks/dot-402 - Register-the-agentsview-AppImage-in-the-desktop-launcher-with-its-icons.md
```

**The hook does not merge for you.** It reports; the reconciliation is a
decision. That is deliberate: an automatic merge of `main` into a feature
branch during a push is a write the author did not ask for, on a branch they
may not be looking at.

### Dirty main checkouts

The check lets git decide, rather than refusing on any uncommitted file. A
background process rewrites `.lore.md` in the main checkout continuously, and
concurrent sessions share that checkout, so a blanket "refuse if dirty" would
gate every push on another session's working state.

Git fast-forwards around edits it does not need to touch and refuses when an
incoming commit would overwrite one. The hook reports git's answer either way.
A diverged local `main` — local commits that `origin/main` lacks — is refused
outright and never rebound by the hook; reconciling it is the author's call.

## Decision record

Adopted 2026-11-05 after checking Worktrunk 0.81.0's `--help`, GitHub's REST
reference, and the real repository settings. GitHub's update-branch API is the
native clean-merge operation, with `expected_head_sha` concurrency protection;
the workflow never checks out PR code.

Rejected: a checkout-and-merge loop (unnecessary worktree and trust surface);
third-party auto-update actions (another dependency for a native capability);
scheduled rebases or force-pushes (rewrite reviewable history); and treating
the GitHub setting as a portable Git or Gitea/GitLab feature.

Verified before writing the adapter: GitHub PR `behind_by` can be null, so
behindness uses the compare endpoint. `gh api` supports the update operation;
the native setting is `allow_update_branch`. Worktrunk runs `pre-switch` before
creating a worktree.
