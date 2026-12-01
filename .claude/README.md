# Claude Code project settings

[`settings.json`](settings.json) contains the Claude Code settings shared by
this repository. Each setting supports an SF rule. The `rm` deny rule is an
example of a guardrail that restricts what an agent can do.

| Setting | Why it is set | SF rule |
|---|---|---|
| `attribution.sessionUrl: false` | Keeps Claude Code from adding private session links to commit messages and PR descriptions. | [Attribution before the first commit](../factory-os/landing.md#the-landing-protocol) |
| `permissions.deny: ["Bash(rm:*)"]` | Blocks direct `rm` commands through Claude Code's Bash tool. The owner handles file deletion. List cleanup candidates in the ignored `output/cleanup.md` or the project's configured output folder. Other tools still need to follow the same rule. | [Owner-only deletion and cleanup](../factory-os/landing.md#post-merge-cleanup) |
