# Shared scripts

> Last updated: 2026-11-29

Software Factory tracks shared tools here. Projects run the version in their
pinned SF submodule. Each tool documents its dependencies, inputs, and exit
codes so it can run from a fresh checkout, locally or in CI.

## Hygiene checker

[`hygiene.py`](hygiene.py) uses Git and the Python 3 standard library. From
a consuming project's root, run:

```sh
python3 software-factory/scripts/hygiene.py --base origin/main \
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

## Maintaining Python tools

Take project paths and settings as CLI inputs. Keep generated files in
ignored output and use the standard library where it covers the job.
Check in a regression test for each rule whose failure would otherwise
go unnoticed. Run the same test locally and in CI.

From the SF root:

```sh
python3 -B -m unittest discover -s scripts/tests -v
```

The hygiene tests build independent fixture repositories in
`output/hygiene-tests/`. The fixtures contain synthetic data and remain
available for inspection and owner cleanup.

## Shell scripts

Use POSIX `sh` (`#!/bin/sh`) by default for shared shell scripts. Use Bash or
Zsh when a script needs features specific to that shell. Name the interpreter
in the shebang and document it as a dependency. Use portable command options
and test with the declared interpreter on the platforms the script supports.
