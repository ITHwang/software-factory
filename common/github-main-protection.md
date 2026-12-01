# GitHub — protect the default branch and configure squash merges

> Last updated: 2026-12-01

## TL;DR

A branch ruleset protects the default branch. Repository settings define what
goes into the squash commit and who handles branch deletion after merge.
Use this when setting up Software Factory or a consuming project on GitHub.
For approval and review procedures, see [Owner approvals](../factory-os/execution.md#owner-approvals).

## Table of Contents

- [Protect the default branch](#protect-the-default-branch)
- [Configure squash commits](#configure-squash-commits)

## Protect the default branch

The owner opens **Settings → Rules → Rulesets**, creates a **branch ruleset**,
sets it to **Active**, and targets the repository's default branch.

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
  [approved SF merge command](../factory-os/landing.md#the-landing-protocol)
  deletes the PR's feature branch.

The default-branch ruleset enforces squash-only merging on that branch.
The repository setting makes squash merging available and supplies its default message.

See also: [Configuring commit squashing](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-squashing-for-pull-requests).
