# How to Use the Software Factory

> Last updated: 2026-07-18

## TL;DR

This repo is the **corporate standard**; consuming projects (**plants**) embed it as
a **git submodule**, work on the submodule's **local `main` only**, publish changes
through **squash-merged PRs**, and move the superproject's submodule pointer **only
when deliberately adopting a version**. This document is the complete operating
procedure for that loop, plus the law governing what content may live here.

**Use this when:**
- adding this repo to a project, or bootstrapping a fresh clone of a plant
- syncing the standard, publishing a change to it, or adopting a new version in a plant
- deciding whether (and in what form) a piece of knowledge belongs in this repo

**If you are an agent working in a plant that embeds this repo: the documents here
are law, and the procedures below are binding instructions.** Read
[`factory-os/README.md`](factory-os/README.md) before operating on any plant's
`docs/` tree.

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
git -C software-factory pull --rebase origin main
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

**Never run bare `git submodule update` after initialization.** It checks out the
pinned (older) commit as a detached HEAD and silently rewinds your working docs.
Recovery, if it happens anyway: `git -C software-factory switch main`. The same
two-step (`--init`, then `switch main` + `pull --rebase`) is the bootstrap for every
fresh clone of a plant.

## Daily work in a plant

- Commit to the submodule's local `main` freely — improvements to the standard are
  staged as ordinary commits, and the plant's agents read the newest local state.
- **Never** `git add software-factory` in the superproject during work (that is the
  adoption act, below — and nothing else).
- Routine sync — run it **before opening a PR**, and **before resuming substantial
  work** after another plant's changes have merged:

```bash
git -C software-factory fetch origin
git -C software-factory rebase origin/main
```

This keeps your local commits stacked on the latest standard, so divergence never
compounds into a large conflict.

## Publishing a change (the PR flow)

```bash
git -C software-factory push origin main:feature/<change-name>
```

- **No local feature branches** — local `main`'s current state is pushed to a remote
  feature branch directly.
- Open the PR `feature/<change-name> → main`. **Always squash-merge.**
- **One open software-factory PR at a time**, across all plants — and do not stack
  new standard edits on local `main` while your PR is open (squash merges destroy
  ancestry; stacking on top of an open PR makes the post-merge reset unsafe).

After the squash merge:

```bash
git -C software-factory fetch origin
git -C software-factory log origin/main..HEAD    # MUST list nothing unmerged
git -C software-factory reset --hard origin/main
```

The `log` check is the safety gate: confirm nothing you still need exists only
locally before the hard reset aligns local `main` with the squashed result.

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
