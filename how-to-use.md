# How to Use the Software Factory

> Last updated: 2026-12-09

## TL;DR

This repo is the **corporate standard**; consuming projects (**plants**) embed it as
a **git submodule**, work on the submodule's **local `main` only**, publish changes
through **squash-merged PRs**, and move the superproject's submodule pointer **only
when deliberately adopting a version**. This document is the complete operating
procedure for that loop, plus the law governing what content may live here.

**Use this when:**
- adding this repo to a project, or bootstrapping a fresh clone of a plant
- syncing the standard, publishing a change to it, or adopting a new version in a plant
- renewing the standard across every checkout at once (the periodic sweep)
- deciding whether (and in what form) a piece of knowledge belongs in this repo

**If you are an agent working in a plant that embeds this repo: the documents here
are law, and the procedures below are binding instructions.** Read
[`factory-os/README.md`](factory-os/README.md) before operating on any plant's
`docs/` tree.

## Table of Contents

| Phase | Section |
|-------|---------|
| 1. Model | [The model](#the-model) |
| 2. Operating loop | [Embedding the standard](#embedding-the-standard-one-time-per-plant) · [Daily work in a plant](#daily-work-in-a-plant) · [Publishing a change](#publishing-a-change-the-pr-flow) · [Adopting a version](#adopting-a-version-the-pointer-rule) · [Renewing the standard (the sweep)](#renewing-the-standard-the-sweep) |
| 3. Law | [Contribution law](#contribution-law) |

## The model

```text
        origin/main (this repo — THE standard)
              ▲ squash-merge PRs          │ fetch + rebase
              │ (proven improvements)     ▼ (stay current)
   ┌──────────┴───────────┬──────────────┴────────┐
   │ plant A              │ plant B               │ …
   │  software-factory/   │  software-factory/    │
   │   local main = origin/main + local commits   │
   │  superproject pointer → an origin/main commit│
   └──────────────────────┴───────────────────────┘
```

Three properties hold at all times:

1. **Local `main` is the only branch a plant uses inside the submodule.** Work
   commits land on it freely; it may run ahead of `origin/main` between PRs. The
   reason is simplicity: one branch means zero branch bookkeeping inside a
   submodule — simple is better, and we do not overcomplicate.
2. **The superproject's submodule pointer only ever references commits that exist on
   `origin/main`.** A fresh clone therefore never hits a broken pointer. The pointer
   may *lag* your local docs — that is intended; adopting a newer version is an
   explicit act (below).
3. **`origin/main` is the single reconciliation point.** Divergence between plants is
   temporary by construction: every improvement flows through one squash-merged PR,
   and every plant rebases onto the result.

## Embedding the standard (one-time per plant)

```bash
git submodule add https://github.com/ITHwang/software-factory.git software-factory
git submodule update --init                      # the ONLY time this command is used
git -C software-factory switch main
git -C software-factory fetch --no-prune origin
git -C software-factory rebase origin/main
```

Then set `ignore = all` in the plant's `.gitmodules`, so the pointer lag never shows
up as noise in `git status` / `git diff` (and never gets committed by a reflexive
`git add -A`):

```ini
[submodule "software-factory"]
    path = software-factory
    url = https://github.com/ITHwang/software-factory.git
    ignore = all
```

Then copy SF's Claude Code settings into the plant's own `.claude/settings.json`,
beside the plant's other settings. A Claude Code session reads only the project
root's `.claude/`, never a submodule's, so SF's own file does not reach the
plant's sessions. Copy every rule of SF's [`.claude/settings.json`](.claude/settings.json),
with the plant's path to the merge script; today the set is:

```json
{
  "attribution": {
    "sessionUrl": false
  },
  "permissions": {
    "allow": ["Bash(python3 -I software-factory/scripts/merge_wo.py:*)"],
    "deny": ["Bash(rm:*)", "Bash(git worktree remove:*)", "Bash(git -C * worktree remove:*)"]
  }
}
```

[`.claude/README.md`](.claude/README.md) says why each one is set. When an adopted
version changes these settings, update the plant's copy in the same PR as the pointer.

**Never run bare `git submodule update` after initialization.** It checks out the
pinned (older) commit as a detached HEAD and silently rewinds your working docs.
Recovery, if it happens anyway: `git -C software-factory switch main`. For every
fresh clone, initialize the submodule, switch to its local `main`, then sync
using the commands above. The [owner-only deletion rule](factory-os/landing.md#post-merge-cleanup)
applies to checkout updates that remove local files, except the clean
fast-forward of approved tracked removals defined in that rule.

## Daily work in a plant

- Commit to the submodule's local `main` freely — improvements to the standard are
  staged as ordinary commits, and the plant's agents read the newest local state.
- **Never** `git add software-factory` in the superproject during work (that is the
  adoption act, below — and nothing else).
- Routine sync — run it **before opening a PR**, and **before resuming substantial
  work** after another plant's changes have merged:

```bash
git -C software-factory fetch --no-prune origin
git -C software-factory rebase origin/main
```

This keeps your local commits stacked on the latest standard, so divergence never
compounds into a large conflict.

## Publishing a change (the PR flow)

The owner confirms the proposed result before the first commit for blind
review. This also applies to changes prepared in the standalone clone.

```bash
git -C software-factory push origin main:feature/<change-name>
```

- **No local feature branches** — local `main`'s current state is pushed to a remote
  feature branch directly.
- Open the PR `feature/<change-name> → main`. Use the
  [approved squash merge command](factory-os/landing.md#the-landing-protocol)
  to merge and delete that PR's feature branch.
- **One open software-factory PR at a time**, across all plants — and do not stack
  new standard edits on local `main` while your PR is open (squash merges destroy
  ancestry; stacking on top of an open PR makes the post-merge reset unsafe).

### Protect the default branch on GitHub

Follow the shared [GitHub branch protection guide](common/github-main-protection.md)
to protect the default branch and set the squash commit format in Software
Factory and its consuming projects.

### Realign after the squash merge

After the squash merge, fetch and check what would be discarded:

```bash
git -C software-factory fetch --no-prune origin
git -C software-factory status --short --untracked-files=all
git -C software-factory diff origin/main HEAD
git -C software-factory diff --cached HEAD
git -C software-factory diff
```

A squash merge creates a new commit, so the original commits may still appear
in `origin/main..HEAD` after their changes have landed. Verify the content of
the local commits and working tree against the published result. Review
untracked files separately. Once every local change is represented upstream
or explicitly accounted for, hand the verified checkout to the owner to run
`git -C software-factory reset --hard origin/main` under the
[owner-only deletion rule](factory-os/landing.md#post-merge-cleanup).
If useful local work still exists only in the checkout, stop and preserve it first.

## Adopting a version (the pointer rule)

When — and only when — the plant decides to officially run on a newer standard:

```bash
git add software-factory
git commit -m "Update software-factory to <short-hash>"
```

The pointer commit means exactly one thing: **"this project's official dependency
version moved."** It always points at an `origin/main` commit, never at unpublished
local work. Until a plant adopts, its pointer stays where it was — fresh clones and
CI see the older, published standard, while the working tree tracks the newer one.
If the adopted version changes SF's `.claude/settings.json`, the same PR updates the
plant's copy ([Embedding the standard](#embedding-the-standard-one-time-per-plant)), in
its own commit beside the pointer commit.

## Renewing the standard (the sweep)

Deferral is allowed between sweeps: each checkout stacks commits on its local `main`
and may carry uncommitted edits on top — divergence accumulates by design. The
**sweep** is the batch form of [Publishing a change](#publishing-a-change-the-pr-flow):
one periodic operation that gathers every checkout's divergence, converges it into
one coherent state, reviews it, and lands it as a single squash-merged PR — the one
open PR the rule allows; the freeze below is the "do not stack while a PR is open"
clause extended back to census time. No work order is minted — this repo runs no
Factory OS `docs/` tree, so the sweep borrows only the execution tail, and the
requirements layer the reviewer's
[adversarial blind review (ABR)](factory-os/review.md#adversarial-blind-review)
judges against is the [contribution law](#contribution-law) plus
[`documentation-guidelines.md`](documentation-guidelines.md).

```text
  Ⓗ = owner approval gate

  Ⓗ census             discover every checkout — scan the workspace for each
                       project embedding this repo, plus the standard's own
                       clone; per checkout, list commits ahead of origin/main
                       and every staged/unstaged edit; standard edits FREEZE
                       everywhere until the epilogue completes
  Ⓗ converge           in the standard's own clone, on top of origin/main,
                       collect each checkout's committed and uncommitted
                       changes in the working tree and resolve
                       conflicts semantically into one coherent text; no
                       commits are made in the plants
  Ⓗ confirm result      owner confirms the converged text ─▶ commit for review
  Ⓗ ABR                (review loop — judged against the contribution law;
                       findings hand straight back to the implementer)
  Ⓗ accept approval
     landing            finalize atomic commits ─▶ hygiene re-check on the
                        committed tree ─▶ local push proposal
  Ⓗ push               push the reviewed tip to feature/<sweep-name> ─▶ open one PR
  Ⓗ merge              squash that PR into main on the owner's word
     epilogue           per checkout: fetch ─▶ completeness check ─▶ owner resets
                        local main to origin/main · per plant: pointer bump ("Update
                        software-factory to <short-hash>") via a lightweight PR

  today: ALL boundary gates on · gates come off as the process proves itself
```

- **The hygiene re-check uses SF's shared script alongside the lander's read**
  ([blind review](factory-os/review.md#adversarial-blind-review)): every added
  or changed file of 1 MiB or more lands only with the owner's explicit confirmation,
  and a file of 50 MiB or more never lands.
- **The merge site is the standard's standalone clone.** A temporary worktree
  based on `origin/main` can hold the proposed revision while the source
  checkouts stay frozen. Include the standalone checkout's own divergence in
  the census. On approval, push the reviewed tip from the merge site with
  `git push origin HEAD:refs/heads/feature/<sweep-name>`.
- **Semantic convergence, not textual union** — two checkouts may have evolved the
  same document independently; the converger merges intents into one coherent text
  and flags contested resolutions for the review to judge.
- **The completeness check precedes realignment.** Verify the live checkouts
  against the census, then compare their local changes with the published
  squash result. Use the convergence decisions to account for hunks that
  landed in different language or were deliberately dropped. Preserve and
  investigate any drift from the census before handing off the reset to the owner.
  During this phase, plant submodules only fetch and align with the published commit.
- **Adoption closes the sweep** — a renewal that leaves pointers stale is
  half-done; each plant records the new head with the standard pointer commit
  (and updates its copy of SF's Claude Code settings if they changed),
  **always via a lightweight PR** — even where `main` accepts direct pushes. The
  pointer move is screened and recorded like any other change. Verify the
  proposed gitlink is on Software Factory's `origin/main` and initializes from
  a clean checkout. The freeze ends after the adoption PRs land.

## Contribution law

Everything in this repo obeys four rules — they are what make one standard servable
to every plant:

1. **English only.**
2. **Project-agnostic only.** Content must apply across projects: generic or
   abstract examples, never a specific project's story. Never mention a consuming
   project's name, internal IDs, file paths, architecture, or domain data —
   regardless of that project's visibility. Knowledge born inside a plant is
   **refactored into generic form** before it lands here; if it cannot be made
   generic, it stays in the plant.
3. **Git history is the changelog.** No changelog sections inside documents — a
   change is a commit, its rationale is the PR, and `git log <file>` is any
   document's changelog. Keep only a `> Last updated:` line.
4. **Reference docs follow [`documentation-guidelines.md`](documentation-guidelines.md).**
   Unsettled material incubates in [`draft/`](draft/) until it earns law status.

See also: [`factory-os/README.md`](factory-os/README.md) — the operating system the
plants run under; [`README.md`](README.md) — the repo map.
