# PRD Workflow

## What The User Said

The PRD should be the working source of truth for features, but durable project memory does not need to stay inside the PRD file itself.

When important context, conventions, rules, or skills emerge during implementation, create timestamped Markdown files in `docs/` immediately. Do not wait for a large cleanup pass. These docs are where the project accumulates memory, context, and test knowledge for future agents.

Before implementing a feature or changing the product direction, first write what the user said, then clarify and organize it into a timestamped PRD-style Markdown file.

## Clarified Workflow

Use Markdown files for evolving PRD work, temporary working notes, and permanent project memory.

Docs should be organized into three folders:

1. `docs/prd/` - PRD documents written before starting feature work.
2. `docs/fleeting/` - temporary Markdown notes created while doing the work.
3. `docs/permanent/` - persistent documents converted from useful fleeting notes.

Filename convention:

```text
YYMMDD-HHMM-topic.md
```

Use the timestamp prefix for PRD and fleeting documents.

Examples:

```text
docs/prd/260605-2105-search-filter-redesign.md
docs/fleeting/260605-2137-prd-workflow.md
```

Permanent documents do not need the timestamp prefix. They should use stable descriptive names.

Example:

```text
docs/permanent/prd-workflow.md
```

The PRD file has two parts:

1. Checklist
2. Details for the checklist items

The checklist is dynamic. Use normal CRUD:

- Create new checklist items when new work appears.
- Edit a checklist item's text if the scope changes, then mark it `[x]` when complete.
- Mark checklist items `[x]` when they are finished; do not delete them.
- Preserve the full checklist history as an audit trail of what shipped.

The detail section should explain each checklist item enough that another agent can implement it later.

## Agent Collaboration Across Sessions

The PRD is designed as a hand-off artifact across agents and sessions. The agent that writes the PRD does not have to be the agent that implements it.

- The **writing agent** records what the user said, clarifies it, and stages the work as a checklist with enough detail per item that a fresh agent can pick it up cold.
- The **implementing agent** (possibly a later session, possibly a different agent) reads the PRD, picks an unchecked item, executes the code change, and updates the PRD in place by marking the finished item `[x]`.
- A PRD is **complete when every checklist item is `[x]`**. At that point the PRD file may be archived or deleted at the user's discretion — the completed checklist is the audit trail of what shipped.
- If new work surfaces while implementing, the implementing agent adds checklist items rather than starting a new PRD, so the PRD stays the single source of truth for the active feature.

## Fleeting → Permanent Promotion

Fleeting notes accumulate during implementation. They are the project's short-term memory.

- Create a fleeting note the moment a useful rule, convention, or non-obvious context emerges. Do not wait for a cleanup pass.
- Before a session ends, review `docs/fleeting/` and **promote** any note that codifies a durable convention, recurring decision, or rule future agents must follow into a stable file under `docs/permanent/`.
- A fleeting note that only captures a one-off observation can stay in fleeting and age out naturally.
- Promotion preserves the content but drops the `YYMMDD-HHMM-` prefix and uses a stable descriptive name (e.g. `260605-2137-prd-workflow.md` → `prd-workflow.md`).
- If a permanent doc already covers the same ground, merge the new content in rather than creating a parallel file.

## Rules

- PRD files are the source of truth for active feature work.
- PRD files evolve while implementation happens.
- PRD files should start by recording what the user said and what the agent understood.
- PRD files should organize the discussion before implementation begins.
- PRD files live in `docs/prd/` and use a `YYMMDD-HHMM-` timestamp prefix.
- PRD checklists preserve the full history of work — both unfinished `[ ]` items and completed `[x]` items.
- Mark completed checklist items `[x]` in place; do not delete them.
- A PRD is complete when every checklist item is `[x]`; the file may be archived or deleted at the user's discretion.
- The implementing agent may not be the writing agent — write each checklist item to be readable cold by a fresh agent.
- Implementing agents update the PRD in place: mark finished items `[x]`, add new ones as fresh work surfaces, edit scope when it shifts.
- Redundant explanations should be removed or simplified when they stop helping.
- Temporary working notes created during implementation live in `docs/fleeting/` and use a `YYMMDD-HHMM-` timestamp prefix.
- Durable project memory, conventions, context, and test knowledge should be converted into persistent files in `docs/permanent/`.
- Permanent docs do not need timestamp prefixes.
- Do not hesitate to create small fleeting docs when a useful rule or convention emerges.
- Before a session ends, promote fleeting notes that capture durable rules into `docs/permanent/`.
- Keep project-memory docs practical and immediately useful to future agents.

## Recommended PRD Shape

```text
# PRD: <feature or topic>

## Checklist

- [x] <finished task — kept in place as audit trail>
- [ ] <unfinished task>
  - [x] <finished subtask>
  - [ ] <unfinished subtask>

## Details

### <task name>

<organized detail, constraints, acceptance criteria, references>
```
