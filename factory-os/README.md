# Factory OS — one data model, three loops

> Last updated: 2026-07-25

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
| **Orbit engineering** | [`orbit-engineering.md`](orbit-engineering.md) | The verification loop: scenario suites, promotion gates | **False-green jumps** — regressions promoted because the gate wasn't sound |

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
        CL rows + folds                          │ scenario doc
        flow back in                             │ (a total projection —
        (provenance)                             │  what makes gates sound)
                     │                           ▼
      ┌───────────────────────────┐   gates   ┌───────────────────────────┐
      │         EXECUTION         │◀──────────│     ORBIT ENGINEERING     │
      │ event axis · BR/FR/WO     │  every PR │ verification · promotion  │
      │ "what are we changing"    │  + commit │ "how do we know it holds" │
      └───────────────────────────┘           └───────────────────────────┘
```

Remove any vertex and the other two degrade: without Documentation, Orbit's gates
have no sound scenario source and Execution's changes have nowhere authoritative to
land; without Execution, Documentation receives edits with no provenance; without
Orbit, Execution promotes regressions and Documentation's "current truth" quietly
stops being true.

## The shape: one highway, many cars

A complementary picture for the Execution loop, handy before the tour below:

```text
        FR — "what to do"  (guardrail)
   ═══════════════════════════════════════════════
     ▸ WO   ▸ WO        ▸ WO      cars: parallel work — a DAG
         ▸ WO   ▸ WO               each with CL + execution log
   ═══════════════════════════════════════════════
        S — "how well / acceptance"  (guardrail)

   BR = the highway (scope).   One open at a time (BRs are sequential).
   WO = the cars (execution).  Many at once — a different axis from the BR.
   FR & S = the two guardrails the cars stay between.
```

BR and WO are **orthogonal**: the BR is the *scope/direction* (one active per project at a
time), the WOs are the *motion through it* (many, in parallel). **FR** fixes **what** to
build; **S** fixes **how well** it must behave to be accepted — the two rails that keep
each WO in its lane. (A subproject like a frontend or backend is *not* its own highway; it
shares the project's single lineage — see [`documentation.md`](documentation.md).)

```text
BR/FR CL   requirement decisions
WO CL      implementation decisions and plan changes
WO log     actions, evidence, experiments, failures
```

The two rails are **asymmetric**: the FR is an event-axis document, **BR-local and
mortal** — it seals with its BR (its "S-deltas" are only *planned edits* to the
scenario projection); S is the scenario projection itself, **state-axis and
immortal** — one permanent doc that outlives every BR it guarded. Rails constrain
direction and acceptance, never occupancy — how many cars run at once is the BR's
DAG's business alone.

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

The shortest honest tour of the whole system. Terms are defined in
[`documentation.md`](documentation.md); operations in [`execution.md`](execution.md);
gates in [`orbit-engineering.md`](orbit-engineering.md).

```text
 leadership decision
        │  "we commit to X"
        ▼
 ① BR minted ─────────────── planning ──────────────────────────────
 │  a charter: purpose, definition, necessity, feature outline.
 │  FE/BE/design discuss on the BR; the designer produces UI specs
 │  (HTML) — an input, never a source of truth.
 │  FRs are authored under the BR: concrete specs, written as DELTAS
 │  against the current permanent docs (a brand-new feature's delta
 │  is the whole spec).
 ▼
 ② BR active ──────────────── the loop ─────────────────────────────
 │
 │   ┌──▶ WO opened (a work order under the BR — 0/1/N PRs)
 │   │      │ work happens; scenario specs implemented/updated
 │   │      ▼
 │   │    orbit gates spin as the WO works, up to target  ◀── ORBIT
 │   │      │ green
 │   │      ▼
 │   │    requirement change → LAND THREE WAYS, atomically:
 │   │      · a CL row in the owning BR/FR changelog (delta + rationale)
 │   │      · the permanent docs edited IN THE SAME MOTION,          ◀── the fold
 │   │        each changed sentence citing BRnnn-FRnnn-CLnnn              is continuous,
 │   │      · scenario deltas landed in the scenario doc               not deferred
 │   │    WO plan change → BRnnn-WOnnn-CLnnn
 │   │    execution evidence → WO execution log
 │   └────┘ (repeat per WO; FRs settle one by one)
 ▼
 ③ BR committed ───────────── the seal ─────────────────────────────
 │  gate: all FRs settled · permanent reflected & cited · scenario
 │  suite green · success criteria met.
 │  The BR becomes one sealed commit on the project's requirement
 │  lineage. Only committed HEAD may receive a gap amendment in place.
 ▼
 ④ the spawn ────────────────────────────────────────────────────────
    the enriched permanent docs are the onboarding surface leadership
    reads to decide what's next — the next BR is conceived from the
    state the last one left behind.
```

Maintenance follows one short route:

```text
maintenance
    ├─ active BR exists ──▶ add WO there
    └─ no active BR ──────▶ amend committed HEAD in place
                              (BR stays committed; bundle stays put)
```

Two properties make this agent-automatable rather than merely tidy:

1. **Current truth is directly readable.** An agent (or a new engineer) reads
   `docs/permanent/` and knows the product — no replaying history, no git
   archaeology. History is one grep away through citation paths, never a prerequisite.
2. **The gate is sound.** Because the scenario doc is a *total* projection of the
   requirements (a coverage contract, enforced in both directions), "all green" at an
   orbit actually means "nothing we promised is broken" — which is what lets agents
   evolve the product unattended. The chain is spelled out in
   [`documentation.md` § Coverage contracts](documentation.md#coverage-contracts--why-totality-is-load-bearing).

## Reading order

1. **This README** — the frame (you are here).
2. [`documentation.md`](documentation.md) — the data model. Everything else uses its
   vocabulary.
3. [`execution.md`](execution.md) — how BRs, FRs, and WOs actually run day to day.
4. [`orbit-engineering.md`](orbit-engineering.md) — how anything gets promoted.
