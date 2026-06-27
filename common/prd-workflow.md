# PRD Workflow

## Philosophy

PRDs are living work items and design artifacts.

Each PRD represents a task, feature, investigation, design effort,
implementation plan, or architectural change. PRDs should be preserved after
completion rather than deleted. Completed PRDs should be moved to
`docs/prd/done/` to preserve implementation history and project context.
Discarded PRDs that may contain reusable context should be moved to
`docs/prd/deleted/` instead of being permanently removed.

For active work, the PRD is the working source of truth for requirements,
decisions, implementation context, and the checklist of work to complete. The
dashboard in `docs/prd/README.md` is the working source of truth for project
state across PRDs.

Treat the documentation system as a lightweight project operating system:

- PRD files contain detailed implementation plans and execution context.
- `docs/prd/README.md` contains project state.
- PRD IDs provide stable identity.
- The Work Tree represents hierarchy and lineage.
- The Current Queue represents execution order.
- The `done/` folder preserves implementation history.
- The `deleted/` folder preserves discarded PRDs for possible reuse.
- `docs/permanent/` stores durable knowledge.
- `docs/fleeting/` stores temporary or evolving knowledge.

The system should optimize for long-term maintainability, project memory, and
AI-agent collaboration.

## Directory Structure

```text
docs/
├── permanent/
├── fleeting/
└── prd/
    ├── README.md
    ├── 001-project-setup.md
    ├── 002-authentication.md
    ├── 003-oauth.md
    ├── 004-rbac.md
    ├── ...
    ├── done/
    └── deleted/
```

## PRD IDs

PRD filenames must start with a zero-padded 3-digit identifier.

Examples:

```text
001-project-setup.md
002-authentication.md
003-oauth.md
004-rbac.md
```

IDs are assigned sequentially when a PRD is created. The ID represents creation
order only.

IDs must not encode:

- Hierarchy.
- Dependency relationships.
- Execution order.
- Priority.

Once assigned, a PRD ID should never change, even when the PRD moves to
`docs/prd/done/`.

## Separation Of Concerns

The workflow intentionally separates identity, hierarchy, and execution order.

### Identity

Identity is represented by the PRD ID.

Example:

```text
003-oauth.md
```

### Hierarchy And Relationships

Hierarchy and relationships are represented in `docs/prd/README.md` using a
tree structure.

Example:

```markdown
- [ ] 002 Authentication
  - [ ] 003 OAuth
    - [ ] 005 Google OAuth
    - [ ] 006 Apple OAuth
  - [ ] 004 RBAC
```

### Execution Order

Execution order is represented in `docs/prd/README.md` using a queue or
priority list.

Example:

```markdown
1. 004 RBAC
2. 005 Google OAuth
3. 002 Authentication
```

Execution order may change over time and should not be coupled to the PRD ID.

## README Responsibilities

`docs/prd/README.md` serves as the operational dashboard for the PRD system.
It is the source of truth for project state, queue, hierarchy, completion
status, and historical summaries.

It should contain these sections.

### Current Queue

Ordered list of the next PRDs to work on.

### Work Tree

Hierarchical representation of the project structure and lineage. Checkboxes
should reflect completion status.

Example:

```markdown
## Work Tree

- [x] 001 Project Setup
- [ ] 002 Authentication
  - [ ] 003 OAuth
    - [ ] 005 Google OAuth
    - [ ] 006 Apple OAuth
  - [ ] 004 RBAC
```

### Completed Work

List completed PRDs with concise summaries. Each completed PRD should include a
brief summary describing:

- What was implemented.
- Key decisions made.
- Important context future contributors should know.

The goal is that someone can understand the project's evolution without opening
historical PRD files.

### Discarded Work

List discarded PRDs with concise reasons. Discarded PRDs should be removed from
the Current Queue, kept out of active acceptance criteria, and preserved in
`docs/prd/deleted/` for possible future reuse.

### Recommended `docs/prd/README.md` Template

```markdown
# PRD Dashboard

## Purpose

This document is the operational dashboard for project PRDs. It tracks active
work, execution order, project hierarchy, completion status, discarded-work status, and completed-work
summaries.

## Current Queue

| Order | PRD | Title | Status | Notes |
|---:|---|---|---|---|
| 1 | [004](004-rbac.md) | RBAC | Ready | Next implementation target. |
| 2 | [005](005-google-oauth.md) | Google OAuth | Draft | Depends on OAuth foundation. |
| 3 | [002](002-authentication.md) | Authentication | Active | Parent workstream. |

## Work Tree

- [x] [001 Project Setup](done/001-project-setup.md)
- [ ] [002 Authentication](002-authentication.md)
  - [ ] [003 OAuth](003-oauth.md)
    - [ ] [005 Google OAuth](005-google-oauth.md)
    - [ ] [006 Apple OAuth](006-apple-oauth.md)
  - [ ] [004 RBAC](004-rbac.md)

## Completed Work

| PRD | Title | Completed | Summary |
|---|---|---:|---|
| [001](done/001-project-setup.md) | Project Setup | YYYY-MM-DD | Established the initial project structure, toolchain, and baseline documentation conventions. Key decision: use the checked-in PRD dashboard as the source of truth for queue and hierarchy. |

## Discarded Work

| PRD | Title | Discarded | Reason |
|---|---|---:|---|
| [002](deleted/002-old-approach.md) | Old Approach | YYYY-MM-DD | Discarded because the project direction changed. Preserved for possible reuse. |

## Notes

- PRD IDs identify creation order only.
- Execution order is controlled by the Current Queue.
- Project structure and lineage are controlled by the Work Tree.
- Completed PRDs are preserved in `docs/prd/done/`.
- Discarded PRDs are preserved in `docs/prd/deleted/`.
```

## Lifecycle

### When A PRD Is Created

1. Assign the next available 3-digit ID.
2. Create a new PRD document in `docs/prd/`.
3. Record what the user said, then clarify and organize it into the PRD before
   implementing feature or product-direction changes.
4. Add a checklist plus details for each checklist item. Write the detail
   section so a fresh agent can pick up the work cold.
5. Update `docs/prd/README.md`:
   - Add the PRD to the Work Tree.
   - Add or update its position in the Current Queue.
   - Maintain completion status.

### During Implementation

1. Update the PRD document as requirements evolve.
2. Keep the PRD checklist dynamic:
   - Create new checklist items when in-scope work appears.
   - Edit a checklist item's text if the scope changes.
   - Mark checklist items `[x]` when they are finished.
   - Preserve completed checklist items as an audit trail.
3. Keep the Work Tree and Current Queue synchronized with reality.
4. If temporary, exploratory, or evolving knowledge is generated, create or
   update documents in `docs/fleeting/`.
5. If new work is outside the PRD's scope, create or update the appropriate PRD
   and dashboard entries rather than hiding that work inside the wrong PRD.

Examples of fleeting knowledge:

- Research notes.
- Investigations.
- Implementation plans.
- Experiments.
- Temporary findings.
- Work-in-progress documentation.

### When A PRD Is Completed

1. Mark the PRD as completed in the Work Tree.
2. Add a summary to the Completed Work section.
3. Move the PRD file to `docs/prd/done/`.
4. Preserve the original PRD ID.
5. Review the completed work and capture any resulting knowledge:
   - Create or update documents in `docs/permanent/*.md` for durable knowledge.
   - Create or update documents in `docs/fleeting/*.md` for temporary,
     investigative, or evolving knowledge.
6. Update `docs/prd/README.md` so project state, queue, hierarchy, completion
   status, and historical summaries remain accurate.

A PRD is complete when its in-scope checklist items are `[x]` and the dashboard
has been updated to reflect completion, historical summary, and next queue
state.

### When A PRD Is Discarded

1. Mark the PRD as discarded in the dashboard.
2. Remove the PRD from the Current Queue.
3. Move the PRD file to `docs/prd/deleted/`.
4. Preserve the original PRD ID.
5. Add a concise reason to the Discarded Work section.
6. Keep any reusable context in the discarded PRD, but make clear that it is no
   longer active scope or acceptance criteria.

Use `docs/prd/deleted/` when the project direction changes and the PRD may
still contain useful text, methodology, or decisions. Do not permanently delete
that context unless the user explicitly asks for deletion.

## Knowledge Management

### `docs/permanent/`

Use for durable knowledge that should remain useful long after the originating
PRD is completed.

Examples:

- Architecture and system design.
- Domain knowledge.
- Technical standards.
- Operating procedures.
- Conventions and guidelines.
- Long-term project decisions.

If a permanent document already covers the same ground, merge new durable
knowledge into that file rather than creating a parallel document.

### `docs/fleeting/`

Use for knowledge that may evolve, become obsolete, or primarily exists to
support ongoing work.

Examples:

- Research notes.
- Investigations.
- Implementation plans.
- Experiments.
- Temporary findings.
- Work-in-progress documentation.

Documents in `docs/fleeting/` may be created or updated both during
implementation and after PRD completion.

Create a fleeting note as soon as useful context, test knowledge, a convention,
or a non-obvious implementation finding emerges. Do not wait for a large cleanup
pass. Before a session ends or a PRD is completed, review `docs/fleeting/` and
promote any note that codifies a durable convention, recurring decision, or rule
future contributors must follow into `docs/permanent/`.

## Agent Collaboration Across Sessions

The PRD system is designed as a handoff mechanism across agents and sessions.
The agent that writes the PRD does not have to be the agent that implements it.

- The writing agent records what the user said, clarifies it, and stages the
  work with enough detail that a fresh agent can pick it up cold.
- The implementing agent reads the PRD, chooses work from the Current Queue,
  executes the change, and updates the PRD plus `docs/prd/README.md`.
- If new work surfaces while implementing, add or update PRDs and dashboard
  entries so the queue, hierarchy, and completion state remain accurate.
- Implementing agents mark finished checklist items `[x]` in place and preserve
  the completed items as the record of what shipped.
- Redundant explanations should be removed or simplified when they stop helping.

## Individual PRD Template

Use this formal structure for each PRD. Sections may be omitted only when they
do not apply to the work item.

```markdown
# PRD: <feature, task, investigation, or design topic>

## Metadata

| Field | Value |
|---|---|
| PRD ID | <001> |
| Status | Draft / Ready / Active / Blocked / Tentative / Done / Discarded |
| Owner | <person or agent, if known> |
| Created | YYYY-MM-DD |
| Updated | YYYY-MM-DD |
| Parent PRD | <ID and link, or None> |
| Related PRDs | <IDs and links, or None> |

## What The User Said

<source request or initiating context>

## Understanding

<clarified scope, goals, non-goals, constraints>

## Objective

<the outcome this PRD must produce>

## Background

<context needed to understand why this work exists>

## Scope

### In Scope

- <included work>

### Out Of Scope

- <excluded work>

## Requirements

- <functional, technical, product, or process requirement>

## Design And Approach

<proposed implementation or investigation approach, including key decisions>

## Acceptance Criteria

- [ ] <observable condition that proves the work is complete>

## Checklist

- [x] <finished task, kept in place as audit trail>
- [ ] <unfinished task>
  - [x] <finished subtask>
  - [ ] <unfinished subtask>

## Details

### <task name>

<organized detail, constraints, acceptance criteria, references>

## Dependencies

- <dependency, owner, or prerequisite>

## Risks And Open Questions

- <risk, uncertainty, or unresolved decision>

## Completion Summary

Complete this section when the PRD is moved to `docs/prd/done/`.

- Implemented:
- Key decisions:
- Follow-up work:
- Durable knowledge captured in `docs/permanent/`:
- Fleeting notes left in `docs/fleeting/`:
```
