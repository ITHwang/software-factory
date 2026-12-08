# GitHub — protect the default branch and configure squash merges

> Last updated: 2026-12-03

## TL;DR

A branch ruleset protects the default branch. Repository settings define what
goes into the squash commit and who handles branch deletion after merge.
Use this when setting up Software Factory or a consuming project on GitHub.
For approval and review procedures, see [Owner approvals](../factory-os/execution.md#owner-approvals).

## Table of Contents

- [Protect the default branch](#protect-the-default-branch)
- [Configure squash commits](#configure-squash-commits)
- [Merge with the SF script](#merge-with-the-sf-script)

## Protect the default branch

The owner opens **Settings → Rules → Rulesets**, creates a **branch ruleset**
named `keep-main-safe`, sets it to **Active**, and targets the repository's
default branch.

- Enable **Restrict deletions** and **Block force pushes**.
- Enable **Require a pull request before merging** and allow **Squash** as
  its only merge method.
- Leave the bypass list empty for the normal workflow.

Set required CI checks and GitHub reviews to fit the project. When the owner
approves in chat and GitHub reviews are outside the workflow, set required
GitHub reviews to zero. The ruleset still requires a PR, and SF's owner
approvals still apply. After saving, check the rules that apply to the target
branch, including any other active rulesets.

See also: [Creating a GitHub ruleset](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository).

## Configure squash commits

The owner opens **Settings → General → Pull Requests**:

- Enable **Allow squash merging**.
- Choose **Pull request title and description** as the default squash commit
  message. The corresponding settings are `squash_merge_commit_title: PR_TITLE`
  and `squash_merge_commit_message: PR_BODY`.
- Leave **Automatically delete head branches** off. The
  [merge step](../factory-os/landing.md#the-landing-protocol) removes the
  WO's worktree first, so the approved SF merge command deletes the PR's
  feature branch here and on GitHub.

The default-branch ruleset enforces squash-only merging on that branch.
The repository setting makes squash merging available and supplies its default message.

See also: [Configuring commit squashing](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-squashing-for-pull-requests).

## Merge with the SF script

With the ruleset and the squash settings above in place, a work order's PR is
merged on the owner's "merge" word with SF's
[merge script](../scripts/README.md#merge-script), from the main checkout:

```sh
python3 software-factory/scripts/merge_wo.py <PR-number> <worktree-path>
```

It does the [merge step](../factory-os/landing.md#the-landing-protocol) in
order and stops at the first problem: it moves the worktree root's ignored `output/` directory, if present,
to `output/worktrees/<YYMMDD>-<branch>/` (never overwriting),
removes the worktree (never with `--force`),
runs `gh pr merge <PR-number> --squash --delete-branch`, and reports what is
left. Run it with `--dry-run` first to see what it would move.
