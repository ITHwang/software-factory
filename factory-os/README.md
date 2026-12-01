# Factory OS — one data model, three loops

> Last updated: 2026-12-01

## What this is

**Factory OS** is an operating system for software projects that are built and
maintained by AI agents under human direction. It answers one question:

> *How does a project stay **understandable, auditable, and safely evolvable** when
> most of the work — reading, writing, deciding, verifying — is done by agents whose
> context windows are small and whose sessions end?*

The answer has two parts:

- **One data model** — a small set of document species with strict invariants:
  requirements as an append-only event stream, current truth as projections, every
  change carrying a citable provenance path. Defined in
  [`documentation.md`](documentation.md).
- **Three loops** that operate on that data model — each one a pillar document in
  this folder:

| Loop | Document | Manages | Failure mode it prevents |
|---|---|---|---|
| **Documentation** | [`documentation.md`](documentation.md) | The state axis: projections, folds, folders, promotion | **Knowledge rot** — truth scattered, history recoverable only by token-expensive git archaeology |
| **Execution** | [`execution.md`](execution.md) | The event axis: BR lifecycle, FRs, WOs, changelogs | **Scope drift** — work without provenance, handoffs that lose intent |
| **Verification** | [`execution.md`](execution.md#active-the-wo-loop) | The project's tests, static analysis, and other checks, run locally or in CI/CD. [Orbit engineering](orbit-engineering.md) is one approach. | **False-green jumps** — regressions promoted because the gate wasn't sound |

See [SF terminology](../terminology.md) for the definitions of
[verification](../terminology.md#verification) and
[guardrails](../terminology.md#guardrails).

## The triangle

The three loops are not a pipeline. Each one feeds a specific input to the next,
around a cycle:

```text
                      ┌───────────────────────────┐
                      │       DOCUMENTATION       │
                      │  state axis · projections │
                      │  "what is true right now" │
                      └───────────────────────────┘
                     ▲                           │
        CL rows + folds                          │ requirements and
        flow back in                             │ acceptance criteria
        (provenance)                             │
                     │                           ▼
      ┌───────────────────────────┐   gates   ┌───────────────────────────┐
      │         EXECUTION         │◀──────────│       VERIFICATION        │
      │ event axis · BR/FR/WO     │  project  │   tests · static analysis │
      │ "what are we changing"    │   checks  │ "how do we know it holds" │
      └───────────────────────────┘           └───────────────────────────┘
```

Remove any vertex and the other two degrade: without Documentation, verification
lacks acceptance criteria and Execution's changes have nowhere authoritative to
land; without Execution, Documentation receives edits with no provenance; without
verification, Execution promotes regressions and Documentation's "current truth" quietly
stops being true.

## The shape: several highways, many cars

The Execution loop in one picture, from a BR down to the project's one main line:

```text
                 BR        the epic: why, and what "done" means
               /    \
             FR      FR     the spec: what to build (optional)
            /  \       \
          WO    WO      WO   the task: one piece of work, with its log
           │ \  /│       │
           │  X  │       │   loosely coupled: each WO ≥ 1 PR, each PR ≥ 1 WO
           │ /  \│       │   (typically one WO lands as one PR)
          PR    PR      PR   the delivery: a reviewed change
            \    │     /
   main  ─●──●──●──●──●──▶   one line, like git's main branch
```

The same picture as highways, two BRs active at once:

```text
        FR — "what to do"
   ═══════════════════════════════════════════════  BR002 · active
     ▸ WO   ▸ WO        ▸ WO      cars: parallel work — a DAG
         ▸ WO   ▸ WO               each with CL + execution log
   ═══════════════════════════════════════════════
        "how well / acceptance"

        FR — "what to do"
   ═══════════════════════════════════════════════  BR003 · active
     ▸ WO        ▸ WO
   ═══════════════════════════════════════════════
        "how well / acceptance"

   BR = a highway (the scope). Several may be active at once.
   WO = a car (the work).      Many at once, in one BR and across BRs.
   FR = what to build.
   acceptance = how well it must work
                (scenario tests in software; elsewhere, the project's own checks).
```

**An analogy: a building project.**

- **BR** = the project order: "a café, open by March, 30 seats". It says why, and when it's done.
- **FR** = the blueprint for one part: "the kitchen: this layout, these appliances".
- **WO** = a crew's job ticket: "install the sink".
- **PR** = an inspected delivery onto the site. A big ticket may arrive in several
  deliveries, and one delivery may carry several tickets.
- **main** = the building as it stands today.

**Between BRs.** Several orders on the same building: the café is open (finished; only
warranty fixes now); a terrace and a second floor are built at the same time; their
deliveries reach the one building in the order they are inspected; when both crews need
the same wall, the second adjusts to what the first built.

```text
time ─────────────────────────────────────────────────────────────▶
BR001  [active ════════════════════ done]  · · · · fix · ·
BR002            [active ══════════════════════════════════ done]
BR003                                [active ══════════════════════▶

main   ─●──●──●──●──●──●──●──●──●──●──●──●──●──●──●──●──●──▶
         1  1  1  2  1  2  1  2  2  1  2  3  2  3  1f 3  3
         (each ● = one PR merged; the number = which BR's WO it carries;
          1f = a fix-only WO under BR001 after it is done)
```

BR and WO are **orthogonal**: a BR is the scope; its WOs are the work moving through it.
The two rails keep each WO in its lane: the FR says **what** to build, acceptance says
**how well** it must work. A subproject, such as a frontend or backend, is *not* its own
highway: its WOs land on the project's one main line (see
[`documentation.md`](documentation.md#br--business-requirement)).

```text
BR/FR CL   requirement decisions
WO CL      implementation decisions and plan changes
WO log     actions, evidence, experiments, failures
```

The two rails are **asymmetric**. The FR is on the event axis and belongs to one BR:
it ends with its BR. Acceptance is on the state axis and outlives every BR it guarded.
In software it is the scenario suite ([S](documentation.md#s--scenario-tests), an
optional practice), and an FR's "S-deltas" are only planned edits to it. Rails set
direction and acceptance, never how many cars run at once: that is the BR's DAG's job.

## Two archives — where this folder sits

A factory keeps two distinct archives, and so does a repo running Factory OS:

```text
  software-factory/            docs/
  (this repo, embedded as      (each project's own)
   a submodule per project)
  ┌─────────────────────┐      ┌──────────────────────────────┐
  │ THE FACTORY'S OWN   │      │ THE PRODUCT'S RECORDS        │
  │ MANUAL (SOP)        │      │                              │
  │                     │      │  event axis   state axis     │
  │ · this folder       │      │  (BR/FR/CL,   (permanent/ =  │
  │ · how we work,      │      │   WOs —        projections   │
  │   at any plant      │      │   append-only) — in-place)   │
  └─────────────────────┘      └──────────────────────────────┘
         maturation ▲                    ▲
         (kaizen)   │                    │ every change cites its
   plant → corporate│standard           │ event-axis provenance
```

This folder is part of the factory's manual: process, not product. This repo **is**
the corporate standard — each consuming project (a "plant") embeds it and runs under
its law. Improvements proven in a plant by application flow back here through PRs;
the mechanics of that loop are defined in [`how-to-use.md`](../how-to-use.md).

## One full lifecycle, end to end

The [documentation guide](documentation.md) defines the records.
The [execution guide](execution.md) follows work from mint through completion
and links to [blind review](review.md), [landing](landing.md), and
[reporting](reporting.md) at the relevant steps.

```text
 leadership decision
        │  "we take on X"
        ▼
 ① BR minted ─────────────── the mint proposal ─────────────────────
 │  a charter: purpose, definition, necessity, feature outline.
 │  FE/BE/design discuss on the BR; the designer produces UI specs
 │  (HTML) — an input, never a source of truth.
 │  FRs are authored under the BR: concrete specs, written as DELTAS
 │  against the current permanent docs (a brand-new feature's delta
 │  is the whole spec). On the owner's word the BR is minted; it is
 │  active from then.
 ▼
 ② BR active ──────────────── the loop ─────────────────────────────
 │
 │   ┌──▶ WO minted (a work order under the BR — typically one PR)
 │   │      │ work happens; scenario specs implemented/updated (if kept)
 │   │      ▼
 │   │    the WO follows the project's verification process
 │   │      │ green
 │   │      ▼
 │   │    requirement change → LAND THREE WAYS, atomically:
 │   │      · a CL row in the owning BR/FR changelog (delta + rationale)
 │   │      · the permanent docs edited IN THE SAME MOTION,          ◀── the fold
 │   │        each changed sentence citing BRnnn-FRnnn-CLnnn              is continuous,
 │   │      · scenario deltas landed in the scenario doc (if kept)     not deferred
 │   │    WO plan change → BRnnn-WOnnn-CLnnn
 │   │    execution evidence → WO execution log
 │   └────┘ (repeat per WO; FRs settle one by one)
 ▼
 ③ BR done ────────────────── the gate ────────────────────────────
 │  gate: every FR settled or dropped with a row · permanent
 │  reflected & cited · acceptance green · success criteria checked
 │  (each unmet one a row for a new BR).
 │  The bundle moves to docs/done/ as a frozen record. Once a BR is
 │  done, it takes no new scope.
 ▼
 ④ the spawn ────────────────────────────────────────────────────────
    the enriched permanent docs are the onboarding surface leadership
    reads to decide what's next — the next BR is conceived from the
    state the last one left behind.
```

Maintenance follows one short route:

```text
maintenance
    ├─ inside an active BR's scope ──▶ add WO there
    ├─ a fix to a finished BR ───────▶ fix-only WO under it (it stays done)
    └─ new scope ────────────────────▶ a new BR
```

Two properties make this agent-automatable rather than merely tidy:

1. **Current truth is directly readable.** An agent (or a new engineer) reads
   `docs/permanent/` and knows the product — no replaying history, no git
   archaeology. History is one grep away through citation paths, never a prerequisite.
2. **The gate checks the project's acceptance criteria.** With orbit engineering,
   because the scenario doc is a *total* projection of the
   requirements (a coverage contract, enforced in both directions), "all green" at an
   orbit actually means "nothing we promised is broken" — which is what lets agents
   evolve the product unattended. The chain is spelled out in
   [`documentation.md` § Coverage contracts](documentation.md#coverage-contracts--why-totality-is-load-bearing).

## Reading order

1. **This README** — the frame (you are here).
2. [`documentation.md`](documentation.md) — the data model. Everything else uses its
   vocabulary.
3. [`execution.md`](execution.md) — how BRs, FRs, and WOs actually run day to day.
4. [`orbit-engineering.md`](orbit-engineering.md) — one way to verify and promote across environments.
5. [`orchestrator.md`](orchestrator.md) — how one orchestrator agent works for the owner and runs a
   tree of agents.
6. [`review.md`](review.md) — how to set the blind, run review rounds, and record findings.
7. [`landing.md`](landing.md) — how to prepare, push, merge, and clean up a change.
8. [`reporting.md`](reporting.md) — how to brief the owner and deliver reports.
