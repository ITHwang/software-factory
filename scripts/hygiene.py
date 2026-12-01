#!/usr/bin/env python3
"""Check the content and metadata a Git branch would publish."""

import argparse
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys


MIB = 1024 * 1024
CONTENT_CHECKS = {
    "possible credential": re.compile(
        rb"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
        rb"sk-(?:proj-)?[A-Za-z0-9_-]{20,}|(?:AKIA|ASIA)[A-Z0-9]{16})\b|"
        rb"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----"
    ),
    "possible agent session link": re.compile(
        rb"https?://(?:claude\.ai/code|chatgpt\.com/codex)/(?:tasks/)?"
        rb"(?:session[_-]|task[_-])[A-Za-z0-9_-]+"
    ),
}
UNINTENDED_SUFFIXES = {".bak", ".log", ".orig", ".pyc", ".swp", ".tmp"}


def git(repo, *args):
    return subprocess.check_output(["git", "-C", repo, *args])


def commit_sha(repo, revision):
    return git(repo, "rev-parse", "--verify", "--end-of-options", revision + "^{commit}").strip().decode()


def content_findings(content):
    return [label for label, pattern in CONTENT_CHECKS.items() if pattern.search(content)]


def changed_blobs(records):
    fields = iter(records.split(b"\0"))
    for metadata in fields:
        if not metadata:
            break
        path = next(fields)
        _, mode, _, blob, _ = metadata.split()
        if mode != b"160000":
            yield path.decode("utf-8", "surrogateescape"), blob.decode()


def inspect_change(repo, scope, records, inspected):
    failures = 0
    for path, blob in changed_blobs(records):
        file = PurePosixPath(path)
        if file.name == ".DS_Store" or "__pycache__" in file.parts or file.suffix in UNINTENDED_SUFFIXES:
            print(f"FAIL {scope}: unintended artifact {path!r}")
            failures += 1

        if blob not in inspected:
            size = int(git(repo, "cat-file", "-s", blob))
            findings = content_findings(git(repo, "cat-file", "blob", blob)) if size < 50 * MIB else []
            inspected[blob] = (size, findings)
        size, findings = inspected[blob]
        if size >= 50 * MIB:
            print(f"FAIL {scope}: {path!r} is {size} bytes (limit is below 50 MiB)")
            failures += 1
        elif size >= MIB:
            print(f"OWNER REVIEW {scope}: {path!r} is {size} bytes")
        for finding in findings:
            print(f"FAIL {scope}: {finding} in {path!r}")
            failures += 1
    return failures


def inspect_text(scope, content):
    findings = content_findings(content)
    for finding in findings:
        print(f"FAIL {scope}: {finding}")
    return len(findings)


def run(args):
    base = commit_sha(args.repo, args.base)
    tip = commit_sha(args.repo, args.tip)
    if subprocess.run(["git", "-C", args.repo, "merge-base", "--is-ancestor", base, tip]).returncode:
        raise ValueError("the base commit must be an ancestor of the tip")

    title = args.pr_title.read_bytes()
    body = args.pr_body.read_bytes()
    if not title.strip() or not body.strip():
        raise ValueError("the PR title and body must both have content")

    options = ("--raw", "--no-abbrev", "-z", "--no-renames", "--no-ext-diff", "--diff-filter=AMT")
    inspected = {}
    failures = inspect_change(args.repo, "final change", git(args.repo, "diff", *options, base, tip, "--"), inspected)

    outgoing = git(args.repo, "rev-list", "--parents", "--reverse", f"{base}..{tip}").decode()
    for line in outgoing.splitlines():
        commit, *parents = line.split()
        if parents:
            records = git(args.repo, "diff", *options, parents[0], commit, "--")
        else:
            records = git(args.repo, "diff-tree", "--root", "--no-commit-id", "-r", *options, commit, "--")
        scope = f"commit {commit[:12]}"
        failures += inspect_change(args.repo, scope, records, inspected)
        failures += inspect_text(f"{scope} message", git(args.repo, "show", "-s", "--format=%B", commit, "--"))

    failures += inspect_text("PR title", title)
    failures += inspect_text("PR body", body)
    if failures:
        return 1
    print(f"Checked {tip[:12]} against {base[:12]}. Resolve any OWNER REVIEW items before pushing.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="repository to check (default: current directory)")
    parser.add_argument("--base", required=True, help="target branch commit")
    parser.add_argument("--tip", default="HEAD", help="commit to publish (default: HEAD)")
    parser.add_argument("--pr-title", required=True, type=Path, help="file with the intended PR title")
    parser.add_argument("--pr-body", required=True, type=Path, help="file with the intended PR description")
    try:
        return run(parser.parse_args())
    except (OSError, subprocess.CalledProcessError, ValueError) as error:
        print(f"Hygiene check could not run: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
