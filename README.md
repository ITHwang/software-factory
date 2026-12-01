# software-factory

> Last updated: 2026-12-01 · owner: ITHwang · status: live standard · license: [LICENSE](LICENSE)

The **corporate standard** for how software projects are run: a project-agnostic
body of law and reference guides for projects built and maintained by AI agents
under human direction.

Two definitions carry the whole model: this repo is the **standard**; a consuming
project is a **plant**. Plants embed this repo as a git submodule, work under its
law, and send proven improvements back here through PRs.

All content is **English-only and project-agnostic** — nothing here may reference
any specific consuming project or its details (the full contribution law lives in
[`how-to-use.md`](how-to-use.md)).

## Map

| Path | What it holds |
|---|---|
| [`how-to-use.md`](how-to-use.md) | How plants embed, sync, and contribute to this repo — the submodule workflow and the contribution law. Binding for agents working in a plant. |
| [`documentation-guidelines.md`](documentation-guidelines.md) | Format law for every reference doc in this repo |
| [`terminology.md`](terminology.md) | Definitions of terms used across Software Factory |
| [`factory-os/`](factory-os/README.md) | **Factory OS** — the project operating system: one data model, three loops (documentation · execution · verification) |
| [`scripts/`](scripts/README.md) | Shared verification tools and their regression checks |
| [`common/`](common/) | Cross-language engineering guides (coding guidelines, agent automation on AWS/GCP, browser harnesses, …) |
| [`py/`](py/README.md) · [`rs/`](rs/) · [`ts/`](ts/) | Language-specific references |
| [`draft/`](draft/) | Incubation area for documents not yet settled law |

**Start here** → [`how-to-use.md`](how-to-use.md)

## Find a guide by task

| Task | Guide |
|---|---|
| Run a blind review | [Adversarial blind review](factory-os/review.md) |
| Prepare, merge, or clean up a PR | [Landing a change](factory-os/landing.md) |
| Brief the owner or deliver a report | [Reporting to the owner](factory-os/reporting.md) |
| Protect the default branch and configure squash commits | [GitHub branch protection](common/github-main-protection.md) |
| Set up browser tooling for an agent | [Claude Code](common/browser-harness-for-claude-code.md) · [Codex CLI](common/browser-harness-for-codex-cli.md) |
| Set up cloud access and deployment for agents | [AWS](common/aws-agent-automation.md) · [GCP](common/gcp-agent-automation.md) |
