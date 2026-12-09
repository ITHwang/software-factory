# Claude Code project settings

> Last updated: 2026-12-09

[`settings.json`](settings.json) contains the Claude Code settings shared by
this repository. Each setting supports an SF rule. The `rm` deny rule is an
example of a guardrail that restricts what an agent can do. A Claude Code
session reads only the project root's `.claude/`, never a submodule's, so each
plant copies these settings into its own, with its own path to the merge script
([Embedding the standard](../how-to-use.md#embedding-the-standard-one-time-per-plant)).

| Setting | Why it is set | SF rule |
|---|---|---|
| `attribution.sessionUrl: false` | Keeps Claude Code from adding private session links to commit messages and PR descriptions. | [Attribution before the first commit](../factory-os/landing.md#the-landing-protocol) |
| `permissions.deny: ["Bash(rm:*)"]` | Blocks direct `rm` commands through Claude Code's Bash tool. The owner handles file deletion. List cleanup candidates in the ignored `output/cleanup.md` or the project's configured output folder. Other tools still need to follow the same rule. | [Owner-only deletion and cleanup](../factory-os/landing.md#post-merge-cleanup) |
| `permissions.deny: ["Bash(git worktree remove:*)", "Bash(git -C * worktree remove:*)"]` | Blocks removing a worktree by hand, with or without `--force`. A worktree is removed only by the [merge script](../scripts/README.md#merge-script), which first saves its root output directory into the main checkout's output folder; removed by hand, it would be deleted without a warning. | [The merge step](../factory-os/landing.md#the-landing-protocol) |
| `permissions.allow: ["Bash(python3 -I scripts/merge_wo.py:*)"]` | Lets an agent run the [merge script](../scripts/README.md#merge-script) on the owner's "merge" word without a permission prompt. The script is the only way a worktree is removed, after it saves the worktree's root output directory, and it stops unless it runs from the main checkout on the PR's base branch, the PR is open, the worktree holds the PR's head commit and nothing in it is uncommitted or untracked. The rule cannot check the owner's word: an agent runs the script only on "merge". The rule covers only Python's isolated mode (`-I`), with any arguments, `--dry-run` included; any other form still asks. In a plant the path is `software-factory/scripts/merge_wo.py`. | [The merge step](../factory-os/landing.md#the-landing-protocol) |
