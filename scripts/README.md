# Shared scripts

> Last updated: 2026-12-09

Software Factory tracks shared tools here. Projects run the version in their
pinned SF submodule. Each tool documents its dependencies, inputs, and exit
codes so it can run from a fresh checkout, locally or in CI.

Run each Python tool with `python3 -I`, Python's isolated mode: the script's
folder and the current folder are not on the import path, `PYTHON*`
environment variables are ignored and user site packages are left out, so a
stray file cannot shadow a module the tool imports.

## Hygiene checker

[`hygiene.py`](hygiene.py) uses Git and the Python 3 standard library. From
a consuming project's root, run:

```sh
python3 -I software-factory/scripts/hygiene.py --base origin/main \
  --pr-title output/pr-title.txt --pr-body output/pr-body.md
```

In the standalone SF checkout, use `scripts/hygiene.py`. Pass the intended
PR base and use `--tip` if publishing a commit other than `HEAD`. Use
`--repo` when calling it from outside the repository being checked. CI needs
the Git history for the full range being pushed. Supply the exact drafted PR
text from the project's ignored output directory.

The script checks the final change and each outgoing commit for common
credential and session-link patterns, unwanted artifacts, and large files.
It also checks commit messages and the drafted PR text. It reports matches
without printing their values.

| Exit code | Meaning |
|---|---|
| `0` | No blocking finding. Any `OWNER REVIEW` item still needs the owner's explicit confirmation. |
| `1` | A blocking hygiene finding. |
| `2` | An invalid invocation or a check that could not run. |

## Merge script

[`merge_wo.py`](merge_wo.py) does the
[merge step](../factory-os/landing.md#the-landing-protocol) on the owner's
"merge" word, so no step can be skipped or done out of order. It uses Git, the
GitHub CLI and the Python 3 standard library. From the main checkout's root:

```sh
python3 -I software-factory/scripts/merge_wo.py <PR-number> <worktree-path> --dry-run
python3 -I software-factory/scripts/merge_wo.py <PR-number> <worktree-path>
```

SF's [`.claude/settings.json`](../.claude/settings.json) allows the merge script in
this `-I` form: `Bash(python3 -I scripts/merge_wo.py:*)` for SF's own checkout,
where the path is `scripts/merge_wo.py`. Each plant copies the rule with its own
path, `Bash(python3 -I software-factory/scripts/merge_wo.py:*)`
([Embedding the standard](../how-to-use.md#embedding-the-standard-one-time-per-plant));
[`.claude/README.md`](../.claude/README.md) says why.

In order, stopping at the first problem:

1. It checks that the PR is open, the main checkout is on the PR's base
   branch, and the worktree holds the PR's branch at the PR's head commit with
   nothing uncommitted or untracked.
2. It moves the worktree root's single ignored `output/` directory, if present,
   to the main checkout's `output/worktrees/<branch>/`. If that destination
   already exists, it stops before anything moves, so nothing is overwritten. Other ignored files (caches, for
   example) go with the worktree.
3. It removes the worktree with `git worktree remove`, never `--force`.
4. It runs `gh pr merge <PR-number> --squash --delete-branch`, which deletes the
   branch here and on GitHub. If the merge fails, it says so: the branch and its
   commits are still there, and `git worktree add <path> <branch>` brings the
   folder back.
5. It confirms the PR is merged, checks that main is clean, explicitly fetches
   the base branch without pruning, and checks it contains the merge commit.
   It fast-forwards to the fetched tip with `--ff-only --no-overwrite-ignore`
   and verifies local HEAD equals that tip. Approved tracked removals are normal. If local changes or a
   failed sync prevent this, it stops and reports what remains, as
   [post-merge cleanup](../factory-os/landing.md#post-merge-cleanup) requires.

`--dry-run` does step 1 and lists what step 2 would move; it changes nothing.

| Exit code | Meaning |
|---|---|
| `0` | Merged, nothing left (or the dry run passed). |
| `1` | Stopped by a check. A stop in step 1 or 2 leaves the worktree in place; after the merge, local sync may remain. |
| `2` | An invalid invocation or a command that failed; a failed merge says what is left and how to bring the folder back. |

## Maintaining Python tools

Take project paths and settings as CLI inputs. Keep generated files in
ignored output and use the standard library where it covers the job.
Check in a regression test for each rule whose failure would otherwise
go unnoticed. Run the same test locally and in CI.

From the SF root:

```sh
python3 -I -B -m unittest discover -s scripts/tests -v
```

The hygiene tests build independent fixture repositories in
`output/hygiene-tests/`. The fixtures contain synthetic data and remain
available for inspection and owner cleanup. The merge sync tests use synthetic
local Git repositories in `output/merge-sync-tests/`.

## Shell scripts

Use POSIX `sh` (`#!/bin/sh`) by default for shared shell scripts. Use Bash or
Zsh when a script needs features specific to that shell. Name the interpreter
in the shebang and document it as a dependency. Use portable command options
and test with the declared interpreter on the platforms the script supports.
