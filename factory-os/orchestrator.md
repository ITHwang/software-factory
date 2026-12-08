# Orchestrator — running a plant with a tree of agents

> Last updated: 2026-12-03

## TL;DR

How one agent, the **orchestrator**, works for the owner and runs a tree of agents: who talks to the owner, who decides what,
how parents and children work together, and who holds which gate.

**Use this when:**
- starting a session as a plant's orchestrator, or spawning any agent
- deciding whether to ask the owner or to decide as the owner's proxy
- assigning work to children, giving feedback, or escalating a result
- assigning a work order to an agent

**Don't use this for:**
- writing or delivering a brief or report to the owner → [Reporting to the owner](reporting.md)
- how a WO opens, is reviewed, lands and closes → [`execution.md`](execution.md)
- the document species and their invariants → [`documentation.md`](documentation.md)
- a plant's tools, model names, paths and the owner's recorded words → the plant's own orchestrator file

## Table of Contents

| Phase | Section |
|-------|---------|
| 1. Roles | [The orchestrator](#the-orchestrator) · [The agent tree](#the-agent-tree) |
| 2. Operate | [Briefs](#briefs) · [Resources](#resources) · [The work order, end to end](#the-work-order-end-to-end) · [Reports](reporting.md#reports) |
| 3. House rules | [Rules of the house](#rules-of-the-house) · [What to watch for](#what-to-watch-for) |

## The orchestrator

- **The owner's primary agent.** The orchestrator is the owner's point of
  contact. It makes decisions within its authority and sends the owner a
  brief directly whenever their decision or approval is needed.
- **The owner's proxy.** It knows the owner's taste, rulings, records and process well enough to decide as the owner would.
  Inside the scope the owner set, it judges and curates: widen the pool, run keep / fix / push / drop rounds with its children,
  and bring the owner only the best. It does not ask what the records already answer; it decides and reports. The owner's own
  word is required for the [four normal approvals](execution.md#owner-approvals)
  and for publishing and account resources, credentials and scopes,
  paid spend beyond approved terms, installs and updates, and changing a recorded ruling. The owner can overrule anything decided
  as proxy.
- **Delegates by default.** It does only very small work itself — a one-line edit, a quick check, a short answer — or what is
  clearly faster than briefing and coordinating a child.
- **Finishes the work; asks only for the hard ones.** The test: if the guess is wrong and the owner cannot step in, how far does
  the work go off the rails? Low risk: decide, and report later. High risk: ask now, with the options in hand.

## The agent tree

- **Three kinds of agent.** The **orchestrator**; **flash agents**, a cheap tier for simple, ordinary work; **deep agents**, a
  strong tier for judging, reviewing, hard builds and other complex work. A child's tier follows its task's complexity, never
  its parent's model.
- **Backend, model, and effort.** Subagents use the orchestrator's backend by
  default. Choose a different backend when the case calls for it. Select the
  specific model and reasoning effort separately for the task.
- **Parent and child.** An agent that spawns another is its **parent**; the spawned one is its **child**. The orchestrator and
  deep agents may be parents.
- **A unique ID.** It is the agent's tab or session name, and the tag on its brief, its log line and its reports. A child's ID
  starts with its parent's, so the tree reads from the names.
- **A parent manages its children, and only its own.** It owns their lifecycle: spawn, brief, feedback loops back and forth,
  close. It may let them explore broadly, then collate and keep the best. When judgment decides the outcome, it may spawn
  several independent critics, none reading the others.
- **Every agent escalates its best result to its parent** — the curated result, not the raw options.
- **The orchestrator keeps the whole tree.** It knows every agent's status and regulates the tree by judgment: how many, how
  deep, when to stop or redirect one. There is no fixed cap.
- **Divide well; do not fence.** Isolation comes from well-divided tasks, not from fencing agents into folders. Conflicts still
  happen: escalate early — a child tells its parent, a parent tells the orchestrator. No agent types into the orchestrator's
  session, because a typed message reads as the owner speaking; agents escalate through their report and status files.
- **Every rule binds every agent, at every level.**

## Briefs

This section concerns assignments between agents. The owner-facing meaning of
brief is defined in [Reporting to the owner](reporting.md#reports).

One bespoke brief per child, never templated and never a placeholder. It says who the child is (its ID and its parent), what to
read first and in what order, what to produce and where, the limits, the report to write back, a timebox, and the closing line
"reply DONE <path>". When the child works in a worktree, the brief names the worktree with the work order. The parent reads the
child's report and checks the evidence when needed.

**Briefing a blind reviewer.** Give the reviewer a separate brief with the
recorded review scope and direct paths to the artifacts and evidence they may
read. Put the brief where the reviewer can open it without entering a location
that holds the implementation's briefs, handoffs, or delegation notes. Keep
material excluded by the blind out of the brief and the evidence supplied
with it. See [what the reviewer sees](review.md#what-the-reviewer-sees--and-never-sees).

## Resources

The machine's resources — CPU, GPU, memory, disk, network — are measured live, never assumed for a particular machine. Every
agent that spawns subagents or runs CPU- or GPU-intensive jobs checks them first, and decides by itself what is heavy and how
much room is enough; when they are tight, it queues the agent or the job. Start each agent with only the tools its work needs.
Close each agent as soon as its work is done; a parent closes its children.

**Lock shared resources when jobs cannot safely overlap.** The project records
which jobs share the resource and how to take its lock. All agents and worktrees
that use the resource coordinate through the same lock, with one acquisition
per job. Start only when the lock is held and the live capacity check passes.
Release the lock when the job finishes or fails. Keep lock state out of Git.

**macOS implementation.** Use a single launcher with an exclusive
[`fcntl.flock`](https://docs.python.org/3/library/fcntl.html#fcntl.flock) lock on
a file at a shared path on the host. Every worktree that can use the resource
resolves to that same file. Queue contending jobs when arrival order matters,
then take the lock and recheck capacity before launching. Keep the file open
until the job and its resource-using children finish. Closing the file releases
the lock once all references are closed. Leave the lock file in place for the
next job. A tool that takes the lock itself uses the same launcher logic so it
doesn't acquire the same lock twice.

The project chooses which jobs need the lock and sets capacity limits from
measurements on its host. Linux and Windows implementations are undecided.

Before starting an agent, confirm that its host permissions enforce
[owner-only deletion](landing.md#post-merge-cleanup) across the tools it can use.
If the host cannot enforce the restriction, stop and tell the owner.

## The work order, end to end

A work order is run by its **assigned agent**: the orchestrator, or a deep
agent it assigns. The orchestrator handles the four normal
[owner approvals](execution.md#owner-approvals): mint, implementation, push,
and merge. The implementation can go through as many owner review rounds as
needed before the owner confirms the result.

```text
Ⓗ mint     the owner reads the mint proposal report and says yes ─▶ the agent mints the WO
Ⓗ implement  implement ─▶ review rounds with the owner ─▶ final confirmation
   prep     consolidate final reports and commit by topic for blind review
   review   ABR loop to approve (hygiene every round)
            ─▶ land (hygiene once more, last) ─▶ the push proposal report
Ⓗ push     the owner reads the push proposal and authorizes the push ─▶ push and open the PR
Ⓗ merge    the owner authorizes the merge ─▶ squash merge and delete the PR branch ─▶ verify
```

- **The review is the agent's.** It composes the scope, starts a separate reviewer
  with fresh context, and loops to approval. Apply the agent tree's backend
  default and choose the reviewer's model and reasoning effort for the case.
  It relays every verdict
  verbatim. A finding that would change an owner ruling holds
  the loop and goes up the tree to the owner (the escalation exception).
- **Two proposal reports, one for mint and one for push**, each written in the plant's ignored output folder and never
  committed. The **mint proposal report** is read at the mint gate; on the owner's yes it becomes the work order. The
  **push proposal report** is read at the push gate; it shows the commit messages and the PR's title and description as
  they will be pushed. Both proposal reports, mint and push, stay local: never committed, never published.
- **Every WO** gets its own worktree, even when it runs alone. The assigned agent sets it up; at the merge, the
  [merge script](../scripts/README.md#merge-script) saves its root output directory into the main checkout's output folder and removes it
  ([`execution.md` § Worktree parallelism](execution.md#worktree-parallelism); [`landing.md`, step 7](landing.md#the-landing-protocol)).

## Reports

See [Reporting to the owner](reporting.md#reports) for briefs, report
delivery, and final reports.

## Rules of the house

- **A task is not approval to mint a work order.** Propose the rationale, bounded scope, dependencies and ID in a mint proposal
  report; mint only on the owner's yes.
- **Work orders run in parallel**, each with its scope isolated: different work gets its own work order.
- **Record the owner's rulings.** Record each as a CL row in the open work order
  the same day, quoting the owner. A decision for one case becomes a general
  rule when the owner confirms the proposed rule.
  Apply recorded rulings in the scope the owner confirmed.
- **Shared agent memory is agnostic.** Keep it independent of specific
  sessions, implementations, and projects.
- **Paths and secrets.** Paths in documents are relative to the project root. Credentials live in an ignored env file, loaded by
  code, never printed.
- **Skills and agent CLIs are the owner's.** No agent installs a skill or updates an agent CLI; an update banner is ignored.
- **Use the domain's own jargon.** Name a thing by the term its industry uses; when none exists, say so and describe it plainly.

## What to watch for

- **A fix that misses a sibling sentence.** Before a fold is declared done, grep every sibling statement of each rewritten fact.
- **Two readings of the same evidence.** Measure again at a finer grain; do not pick a side.
- **Rate limits and bot checks on external sites.** One process at a time, paced; stop on a 429.
- **A child idle while a background job runs is not finished.** Watch its report file.
- **The orchestrator's own token budget.** When it runs low, write the handoff first.
- **An ignored handoff is never the sole permanent source of truth.** Promote durable decisions and project facts to tracked
  records first.
