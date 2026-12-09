#!/usr/bin/env python3
"""Merge a work order's PR the Software Factory way, leaving nothing behind.

Run from the main checkout's root, on the owner's "merge" word:

    python3 -I software-factory/scripts/merge_wo.py <PR-number> <worktree-path> [--dry-run]

In order, and it stops at the first problem:
  1. Checks: the PR is open; the main checkout is on the PR's base branch; the
     worktree is a worktree of this repository (not the main checkout), holds
     the PR's branch at the PR's head commit, and has nothing uncommitted or
     untracked.
  2. Saves the outputs: move the worktree root's ignored `output/` directory,
     if present, to output/worktrees/<branch>/ in the main checkout (a "/" in
     an older branch name becomes "-").
     If that destination already exists, stop without overwriting it. Other
     ignored files (caches, for example) go with the worktree.
  3. Removes the worktree with `git worktree remove` (never --force).
  4. Squash-merges with `gh pr merge <PR> --squash --delete-branch`, which then
     deletes the branch here and on the remote.
  5. Confirms the PR is merged, checks that the main checkout is clean,
     fetches the base branch without pruning and
     fast-forwards it without overwriting ignored files. Tracked removals in
     the approved history are normal; local changes or sync failure stop the
     sync without forcing it. Reports what is left (normally nothing).

--dry-run does step 1 and lists what step 2 would move, and where; it changes
nothing.

Exit codes: 0 merged (or the dry run passed); 1 stopped by a check (a stop in
step 1 or 2 leaves the worktree in place; after the merge, local sync may
remain); 2 an invalid invocation or a command failed (a failed merge says
what is left and how to bring the worktree back).
Uses Git, the GitHub CLI and the Python 3 standard library.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(f"command failed ({r.returncode}): {' '.join(cmd)}\n{r.stderr}")
        sys.exit(2)
    return r.stdout


def stop(msg):
    print(f"STOPPED: {msg}")
    sys.exit(1)


def worktrees():
    """Map each registered worktree path to its branch name (None if detached)."""
    out, cur = {}, None
    for line in run(["git", "worktree", "list", "--porcelain"]).splitlines():
        if line.startswith("worktree "):
            cur = Path(line[9:]).resolve()
            out[cur] = None
        elif line.startswith("branch refs/heads/") and cur is not None:
            out[cur] = line[len("branch refs/heads/"):]
    return out


def confirmed_merge(pr):
    state = json.loads(run(["gh", "pr", "view", pr, "--json", "state,mergeCommit"]))
    if state["state"] != "MERGED" or not (state.get("mergeCommit") or {}).get("oid"):
        stop(f"PR #{pr}: {state['state']}; merge not confirmed; local sync not attempted")
    return state


def sync_main(base, merge_commit):
    """Sync a clean checkout to the fetched remote tip; never force it."""
    if run(["git", "status", "--porcelain", "--untracked-files=all"]).strip():
        stop("PR merged; main checkout has local changes; sync left to the owner")
    remote_ref = f"refs/remotes/origin/{base}"
    run(["git", "fetch", "--no-prune", "origin", f"refs/heads/{base}:{remote_ref}"])
    target = run(["git", "rev-parse", remote_ref]).strip()
    if subprocess.run(["git", "merge-base", "--is-ancestor", merge_commit, target]).returncode != 0:
        stop("PR merged; fetched base does not contain the merge commit; sync left to the owner")
    # --ff-only can report success if HEAD is already ahead of the target.
    # Require an ancestor relation before attempting sync, and exact equality after.
    if subprocess.run(["git", "merge-base", "--is-ancestor", "HEAD", target]).returncode != 0:
        stop("PR merged; local main is not an ancestor of the remote tip; sync left to the owner")
    result = subprocess.run(
        ["git", "merge", "--ff-only", "--no-overwrite-ignore", target],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        sys.stderr.write(result.stderr)
        stop("PR merged; fast-forward failed; sync left to the owner")
    if run(["git", "rev-parse", "HEAD"]).strip() != target:
        stop("PR merged; local and remote tips differ; sync left to the owner")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pr", help="the PR number")
    ap.add_argument("worktree", help="the work order's worktree path")
    ap.add_argument("--dry-run", action="store_true", help="check and list only; change nothing")
    a = ap.parse_args()
    if not a.pr.isdigit():
        print("the PR number must be digits")
        sys.exit(2)

    main_root = Path(run(["git", "rev-parse", "--show-toplevel"]).strip()).resolve()
    if Path.cwd().resolve() != main_root:
        stop(f"run from the main checkout's root ({main_root})")
    wt = Path(a.worktree).resolve()
    known = worktrees()
    if wt == main_root:
        stop("that path is the main checkout, not a work order's worktree")
    if wt not in known:
        stop(f"{wt} is not a worktree of this repository")
    branch = known[wt]
    if not branch:
        stop("the worktree holds no branch (detached)")

    # Step 1: the PR and the worktree agree, and nothing is uncommitted.
    pr = json.loads(run(["gh", "pr", "view", a.pr, "--json", "state,headRefName,headRefOid,baseRefName"]))
    if pr["state"] != "OPEN":
        stop(f"PR #{a.pr} is {pr['state']}, not OPEN")
    base = pr["baseRefName"]
    current = run(["git", "rev-parse", "--abbrev-ref", "HEAD"]).strip()
    if current != base:
        stop(f"the main checkout is on {current}, not on the PR's base {base}")
    if pr["headRefName"] != branch:
        stop(f"PR #{a.pr} is for {pr['headRefName']}, the worktree holds {branch}")
    head = run(["git", "-C", str(wt), "rev-parse", "HEAD"]).strip()
    if head != pr["headRefOid"]:
        stop(f"the worktree's head {head[:8]} is not the PR's head {pr['headRefOid'][:8]}: push first")
    if run(["git", "-C", str(wt), "status", "--porcelain"]).strip():
        stop("the worktree has uncommitted or untracked files")

    # Step 2: preserve the single output directory at the worktree root.
    source = wt / "output"
    dest_root = main_root / "output" / "worktrees" / branch.replace("/", "-")
    if not dest_root.is_relative_to(main_root) or not dest_root.resolve().is_relative_to(main_root):
        stop("the output destination must be inside the main checkout")
    if os.path.lexists(dest_root):
        stop(f"{dest_root.relative_to(main_root)} already exists; nothing moved; ask the owner")
    has_output = os.path.lexists(source)
    if has_output:
        if source.is_symlink() or not source.is_dir():
            stop("worktree output must be a directory, not a symlink or file")
        if subprocess.run(["git", "-C", str(wt), "check-ignore", "-q", "--", "output/"]).returncode != 0:
            stop("worktree output is not Git-ignored")
        if subprocess.run(["git", "check-ignore", "-q", "--", str(dest_root.relative_to(main_root)) + "/"]).returncode != 0:
            stop("destination is not Git-ignored")
        print(f"Output to move: output/ -> {dest_root.relative_to(main_root)}/")
    else:
        print("No worktree output directory to move")
    if a.dry_run:
        print("DRY RUN: nothing changed")
        return 0
    if has_output:
        dest_root.parent.mkdir(parents=True, exist_ok=True)
        os.rename(source, dest_root)

    # Step 3: remove the worktree, never forced.
    run(["git", "worktree", "remove", str(wt)])

    # Step 4: squash-merge; the command deletes the branch here and on the remote.
    m = subprocess.run(["gh", "pr", "merge", a.pr, "--squash", "--delete-branch"], capture_output=True, text=True)
    if m.returncode != 0:
        sys.stderr.write(m.stderr)
        print(f"STOPPED: the merge failed after the worktree was removed. The branch {branch} and its commits are")
        print(f"still here: fix the cause, or bring the folder back with: git worktree add {wt} {branch}")
        sys.exit(2)

    # Step 5: sync the main checkout and report what is left.
    state = confirmed_merge(a.pr)
    sync_main(base, state["mergeCommit"]["oid"])
    local = run(["git", "branch", "--list", branch]).strip()
    remote = run(["git", "ls-remote", "--heads", "origin", branch]).strip()
    print(f"PR #{a.pr}: {state['state']}, squash {(state.get('mergeCommit') or {}).get('oid', '')[:8]}")
    print(f"Output saved in {dest_root.relative_to(main_root)}/" if has_output else "No output directory to save")
    print(f"Worktree {wt}: {'still there' if wt.exists() else 'removed'}")
    print(f"Branch {branch}: local {'still there' if local else 'deleted'}, GitHub {'still there' if remote else 'deleted'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
