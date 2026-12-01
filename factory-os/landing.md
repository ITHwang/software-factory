# Landing a change

> Last updated: 2026-12-01

## TL;DR

Use this guide to check the repository before the first review commit and
prepare an approved change for push and squash merge. It covers sync,
final hygiene, the push proposal, the PR, and cleanup after merge.

The [work-order lifecycle](execution.md#owner-approvals) defines the owner's
approval points. [Adversarial blind review](review.md) defines the review
verdict and the hygiene passes during review.

## Table of Contents

- [The landing protocol](#the-landing-protocol)
- [Post-merge cleanup](#post-merge-cleanup)

## The landing protocol

Run the pre-flight checks before the first commit. Resume landing preparation
once the [review verdict](review.md#the-report) is **approve** and the hygiene
sweep is clean. The lander handles routine reconciliation and sends any decision
reserved for the owner through the orchestrator.

0. **Pre-flight** — before the WO's first commit (made just before the first review round), two checks:
   - **Attribution:** check that the tools in use won't add private session
     links to commit messages or PR text. If they would, stop and ask the
     owner before changing the settings. See the
     [Claude Code project settings](../.claude/README.md) for one implementation.
   - **Squash merge:** every PR lands through a squash merge on the owner's word.
     Check that the repository allows squash merging and uses the PR title and
     description for the squash commit. If the settings differ, ask the owner
     to fix them. See the [GitHub branch protection guide](../common/github-main-protection.md).
1. **Sync** — rebase on the latest remote main; resolve conflicts *and*
   inconsistencies across code and documents: CL renumbering plus every citation path
   that references the moved rows, dashboard/work-tree rows, links.
2. **Atomic commits** — finalize the commits: commit the review record; keep the commits that each hold one
   concern/domain (each review round's fixes count as one) and regroup only those that do not, every file the change
   carries included and the files equal to the approved version plus step 1's reconciliation; every commit message
   says what changed and why, and the PR's title and description are drafted.
3. **Hygiene re-check** — the **last pass** (N + 1), after the last commit, on a clean
   working tree, so it covers exactly what is pushed. ABR's rounds read the change in full;
   this pass reads in full what no reviewer read. Typically that is: the work-order files
   the blind hides; what changed after the last approve (rebase resolutions, the review
   record, fixes); every commit message; and the PR's drafted title and description, since
   they reach the remote too. Anything else no reviewer read in this change, the lander
   finds and reads case by case, and names in the push proposal report. It runs the
   [ABR hygiene sweep](review.md#conduct) (secrets/credentials → large files →
   unintended files → agent attribution) on them. Run Software Factory's shared
   hygiene script over the final change and each outgoing commit. Software Factory
   maintains the script, and projects use the version in their SF submodule.
   SF can share other checks that apply across repositories. Each project owns
   its verification and CI/CD and can invoke SF's checks from its pipeline.
   The size rule applies again: every file of 1 MiB or more is named in the push
   proposal report with the owner's confirmation, and nothing of 50 MiB or more lands.

   See the [shared scripts guide](../scripts/README.md#hygiene-checker) for the
   command, required inputs, and exit codes.
4. **Push proposal report** — written in the plant's ignored output folder, never committed:
   the base SHA synced against, the hygiene results, each review round's verdict,
   and the commit-by-concern plan. This is the landing pass's evidence line — the
   mirror of ABR's in-report sweep record. It includes the commit messages and the PR's
   title and description as they will be pushed. It is never the PR description.
5. **Push gate** — the owner reads the push proposal report and says
   "push".
6. **Push and PR** — push, then open the PR with the title and description shown in
   the push proposal report. The description is a short, accurate summary that a reader
   can trace to its sources. It states what the change does and why, then lists:
   - the work order and the CL rows it carries out;
   - the review record, with its verdict;
   - the [final reports](reporting.md#final-reports);
   - the landing evidence, in one line: the base commit, the review verdict, the hygiene
     result.

   The squash commit on main carries this title and description, including the
   landing evidence line. The detailed push proposal stays in the local output folder.
7. **Merge** — the owner's "merge" (or "push and merge" at the push gate)
   authorizes the squash merge and deletion of that PR's feature branch.
   Run `gh pr merge <PR-number> --squash --delete-branch` with exactly those
   two options, then follow [post-merge cleanup](#post-merge-cleanup).

If the branch changes after step 3 (a rebase, a fix), steps 1–3 run again before the
push.

**Reading squash history.** Use `git log --oneline` to find a landed PR and
`git show <squash-sha>` to read its public summary. On GitHub, the PR's branch
commits can be inspected by fetching `git fetch --no-prune origin refs/pull/<number>/head`
and running `git log FETCH_HEAD ^main`. Use the PR number from the squash
commit. The repository's squash settings belong to the owner, who corrects
them if the pre-flight check fails.

**The boundary** — what step 1 may fix on its own:

| Conflict class | Examples | Handling |
|---|---|---|
| **Mechanical** | numbering, citations, registration rows, links, formatting | Auto-fixed by the lander |
| **Semantic** | two WOs' landed claims genuinely contradicting in permanent | **Escalates to the owner** and lands as a CL row — silently reconciling *meaning* is forbidden: an unreviewed truth change, the exact failure mode this system exists to prevent |

- Together with the minting duty ([§ Worktree parallelism](execution.md#worktree-parallelism))
  this completes the concurrency model: **prevention at minting, mechanical
  reconciliation at landing, owner attention reserved for judgment.**

## Post-merge cleanup

After the owner-approved squash merge, finish cleanup. **This list is
git-only by design** — the WO's record was closed during implementation
([§ WO mechanics](execution.md#wo-mechanics)), so nothing here touches documents:

1. **Fetch without pruning** (`git fetch --no-prune`) and fast-forward local
   main. If the update removes local files, hand the fast-forward to the owner.
2. **List** the stale remote-tracking refs, any merged branches that remain
   (local or remote), and worktrees ready for owner cleanup.
3. **Verify & report** — repository state, any remaining active worktrees or
   branches, and any expected follow-up merge conflicts.

**Owner-only deletion.** In Software Factory and every project, the owner
performs all file and directory deletions, including tracked removals through
Git and worktree cleanup. The only way an agent may delete a branch is through
the approved merge command, which deletes that PR's feature branch on the
remote and locally if present. The owner handles all standalone branch and ref
deletion, including any branch left over after the merge command.
Agents verify the exact targets and expected effect, then hand the operation
to the owner. Wait for the deletion before continuing any step that depends
on it. Moves that preserve the files and leave existing destinations intact
can proceed as part of the work.

Keep the cleanup report at `output/cleanup.md`, or at `cleanup.md` in the
project's configured Git-ignored output folder. List what can be removed,
where it is, and why. The owner uses the report to perform cleanup.
