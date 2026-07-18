# software-factory

> Last updated: 2026-07-18 · owner: ITHwang · status: live standard · license: [LICENSE](LICENSE)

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
| [`factory-os/`](factory-os/) | **Factory OS** — the project operating system: one data model, three loops (documentation · execution · orbit engineering) |
| [`common/`](common/) | Cross-language engineering guides (coding guidelines, agent automation on AWS/GCP, browser harnesses, …) |
| [`py/`](py/) · [`rs/`](rs/) · [`ts/`](ts/) | Language-specific references |
| [`draft/`](draft/) | Incubation area for documents not yet settled law |

**Start here** → [`how-to-use.md`](how-to-use.md)
