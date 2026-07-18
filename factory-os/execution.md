# Execution — running BRs, FRs, and Work Orders

> Last updated: 2026-07-18

## TL;DR

The day-to-day operating procedure of the event axis: how a **BR** is minted from a
leadership decision, planned into **FRs**, executed through **WOs** with the changelog
and fold duties on every truth-changing merge, and finally **committed** through its gate.
Includes
the dashboard spec, the agent-handoff protocol, and templates.

**Use this when:**
- starting an initiative (minting a BR) or a work item (opening a WO)
- merging any PR — the three-way landing checklist lives here
- closing out a BR (commit gate) or deciding bugfix-vs-BR routing

**Don't use this for:**
- what the species *are* and the invariants → [`documentation.md`](documentation.md)
- test levels and promotion gates → [`orbit-engineering.md`](orbit-engineering.md)

## Table of Contents

| Phase | Section |
|-------|---------|
| 1. Lifecycle | [The BR lifecycle](#the-br-lifecycle) · [Planning](#planning-charter--ui-specs--frs) · [Active](#active-the-wo-loop) · [The landing protocol](#the-landing-protocol) · [Commit](#the-commit-gate) · [Early-stop](#early-stop) · [The amend window](#the-amend-window) |
| 2. Work Orders | [WO mechanics](#wo-mechanics) · [Revoking a WO](#revoking-a-wo) · [Routing: BR or WO-only?](#routing-br-or-wo-only) |
| 3. Operations | [IDs & the dashboard](#ids--the-dashboard) · [Worktree parallelism](#worktree-parallelism) · [Agent handoff](#agent-handoff) |
| 4. Reference | [Templates](#templates) |

## The BR lifecycle

```text
   leadership decision
          │ mint
          ▼
   ┌────────────┐     FRs authored,     ┌────────────┐    gate passes    ┌────────────┐
   │  planning   │ ──  UI specs in  ──▶ │   active    │ ────────────────▶│ committed  │
   │ (charter +  │                      │ (WO loop:   │                  │ (immutable │
   │  FR set)    │                      │  execute·   │   early-stop:    │  commit on │
   └────────────┘                      │  fold·gate) │   reduced-scope  │  project   │
                                        └────────────┘   commit, same   │  lineage)  │
                                                          door ────────▶ └────────────┘
   at most ONE active BR per project · no abort state · changelogs close at commit
```

A BR is **one commit in preparation** on its project's single requirement lineage
([model](documentation.md#br--business-requirement)). Everything below is the standard
operating procedure for moving it through its three states.

## Planning: charter → UI specs → FRs

1. **Mint the BR** from the leadership decision: purpose, definition, necessity,
   feature outline, and **success criteria** (the commit gate will check them —
   write them checkable). Open its CL (empty). State: `planning`.
2. **Cross-functional pass**: FE/BE/design read the charter together. The designer
   produces **UI specs (HTML)** — stored as snapshots (raw/design import), always
   *input, never SoT*: when spec and design diverge later, the projection wins and
   the divergence gets a CL row, not a re-read of the HTML.
3. **Author the FRs** under the BR — one per feature, each a **delta spec** against
   the current permanent docs (never a restatement), each with its own empty
   changelog and its **S-deltas**: the scenarios this feature adds/modifies/tombstones
   in the scenario projection.
4. Planning ends when the owner ratifies the FR set. State → `active`.

Planning edits are cheap: while nothing cites the charter yet, reshape freely; once
FRs (or anything else) cite BR-level rows, the cited-row rule already applies.

## Active: the WO loop

The BR's working state. Repeat per work item:

```text
  open WO ─▶ implement ─▶ orbit gates ─▶ merge = LAND THREE WAYS ─▶ next WO
  (a WO,      (code +      (orbit 0       1. CL row(s) in the owning
   under the   scenario     every save,      BR/FR changelog — delta + rationale
   BR; plan +  specs for    orbit 1 on    2. permanent docs edited in the
   checklist)  its S-       the PR —         same motion, each changed
               deltas)      see orbit-       sentence citing BRnnn-FRnnn-CLnnn
                            engineering)  3. S-deltas landed in the
                                             scenario projection
```

**The three-way landing is one atomic duty on every truth-changing merge** — a merge that
changes truth but lands only the code (its CL row missing, or its permanent edit
deferred "for later") is the exact failure mode this system exists to prevent. The
projection is continuous ([invariant 4](documentation.md#invariants)); there is no
end-of-BR batch fold. (A merge that changes *no* truth — a spec-conformant bugfix — has
nothing to fold; the duty binds only truth-changing merges.)

During active, an FR **settles** when its S-deltas are all green in the suite and its
permanent edits are folded and cited. Settled FRs are marked in the BR checklist;
"all FRs settled" is the core commit condition.

## The landing protocol

Every PR lands through the same standing sequence — reconciliation is the **lander's
duty, automated**; it does not route through the owner:

1. **Sync** — rebase on the latest remote main; resolve conflicts *and*
   inconsistencies across code and documents: CL renumbering plus every citation path
   that references the moved rows, dashboard/work-tree rows, links.
2. **Hygiene** — verify no secrets, credentials, or unintended large files are
   included.
3. **Atomic commits** — organize the changes into atomic commits by concern/domain.
4. **PR** — open with a clear summary.

**The boundary**: step 1 auto-fixes only the **mechanical** class — numbering,
citations, registration rows, links, formatting. A **semantic** conflict — two WOs'
landed claims genuinely contradicting in permanent — escalates to the owner and lands
as a CL row; silently reconciling *meaning* is forbidden (an unreviewed truth change —
the exact failure mode this system exists to prevent).

Together with the minting duty ([§ Worktree parallelism](#worktree-parallelism)) this
completes the concurrency model: **prevention at minting, mechanical reconciliation
at landing, owner attention reserved for judgment.**

## The commit gate

All four must hold (invariant 5) — this is the BR's Definition of Done:

- [ ] **All FRs settled** (or explicitly dropped via early-stop rows).
- [ ] **Permanent reflected & cited** — no pending fold; a grep for this BR's citation
      path over `docs/permanent/` matches every claim the BR changed, and no planned
      change is missing. (Totality is procedural — this checkbox is where the
      procedure bites; see [coverage contracts](documentation.md#coverage-contracts--why-totality-is-load-bearing).)
- [ ] **Scenario suite green** at the BR's target orbit — i.e. every scenario whose
      **fidelity floor ≤ the target orbit** passes; scenarios floored above it are
      **visible debt** (the debt check), not a blocked gate
      ([`orbit-engineering.md`](orbit-engineering.md#autonomy--the-orbit-gradient)).
- [ ] **Success criteria** from the charter checked, honestly, item by item.

Then: mark the BR `committed`, close its changelogs (and its FRs' changelogs), move the file
to the done area, update the dashboard. The BR is now an immutable commit on the
lineage — the next BR may be minted.

## Early-stop

There is **no abort** — an active BR's work has already merged into code and
projections and cannot be unwound. To stop early:

1. Record one BR-level CL row: the decision to stop, the reason, the scope cut.
2. For each unfinished FR, a row marking it *dropped/deferred* (these rows are where a
   future BR will pick up the thread — cite them when it does).
3. Run the same commit gate on the **reduced scope** (the fold and suite must be
   green for what *did* land), and commit.

An early-stopped BR is a normal, honest commit with a smaller diff — not a failure
state the system needs special machinery for.

## The amend window

Between BRs (no active BR in the project), HEAD may be amended for issue/bugfix-grade
corrections that genuinely belong to the just-committed BR:

- Allowed: appending clarification rows, fixing errors in *uncited* rows, completing
  a fold the gate should have caught.
- Forbidden: changing the meaning of any **already-cited** row (new superseding row
  instead), reopening scope (new BR instead), amending anything older than HEAD (never).

If a correction doesn't require touching permanent sentences at all, it isn't an amend
— it's a WO-only bugfix (next section) and needs no CL row anywhere.

## WO mechanics

A **Work Order** is the **unit of work** — mapping to **0, 1, or many PRs**, never
defined as "PR-sized" — the work item species, and a **process record only**: plan,
checklist (kept live, items checked in place as the audit trail), execution context, links
to the CL rows it produced. Requirements truth never lives in a WO.

Anatomy: metadata (ID; owning BR — the active one, or the latest for a spec-conformant
fix, never `none`; status; worktree/branch) · objective · in/out scope · checklist ·
execution log (the journey: findings, dead ends — **process here, outcomes in CL rows**;
cite, never copy between the two).

## Revoking a WO

A minted WO whose execution is killed before it runs (evidence disqualifies the
candidate, scope cut, superseded) is **revoked, not silently deleted** — the
revocation is itself an event and lands like one:

1. **CL row in the owning changelog** — the FR that carries the WO (or the BR changelog for
   cross-FR work): the decision, its full rationale, and any re-entry trigger
   ("re-evaluate when X ships"). This row is *the* record; everything else points here.
2. **`git rm` the WO file** — git history is the archive; no `deleted/` folder.
3. **Tombstone row in the charter's work tree** — ID · title · date · one-line reason,
   citing the step-1 CL row. The tombstone is a pointer, not the record.
4. **Strike the FR's affected rows in place** — queue/candidate rows marked *revoked*
   with the CL citation, never removed, so the FR's carried-by set stays honest
   without the file.
5. **Fold as usual if truth moved** — a revocation that changes permanent claims
   (a candidate's tier, a verdict) triggers the normal three-way landing; one that
   only cuts planned work stops at steps 1–4.

A revoked number stays **burned** — WO numbers are never recycled or renumbered
(creation order is the only thing they encode; a gap in the sequence reads as
"tombstone or void", both findable from the work tree).

## Routing: BR or WO-only?

The single discriminator, applied at intake:

```text
  "Does this change require editing a permanent sentence?"
          │
     yes ─┤─ no ──▶ WO-only (spec-conformant bugfix: docs already state the
          │         correct behavior, code drifted). No CL row anywhere.
          ▼
  intent change → the event axis:
     · fits the active BR?            → CL row(s) under it (+ FR if a new feature)
     · no active BR, HEAD's issue?    → amend window rules
     · genuinely new intent?          → mint a BR (micro-BRs are legal — the row is
                                        cheap on purpose; ceremony breeds silent edits)
```

The spec-conformant WO writes no CL row, but it is **not parentless**: it attaches to
the active BR, or — in the gap between BRs — the **latest** one (resume + amend). A WO
never floats free of the lineage.

## IDs & the dashboard

- **BR IDs**: `BRnnn`, sequential per project, minted at creation, never recycled,
  never renumbered. Next = max(bundle ∪ committed ∪ BR tombstones) + 1.
- **FR / WO / CL IDs are BR-local.** FRs and WOs are numbered within their BR
  (`feature-requirements/002-<slug>.md` = `BR001-FR002`; `work-orders/007-<slug>.md`
  = `BR001-WO007`), starting at 001 per BR. CL rows number locally per changelog. The
  **full dash-joined path is the global ID** — `BR001-FR002-CL005` — and citation IDs
  are decoupled from file paths. Numbers encode creation order only — neither
  hierarchy, nor dependency, nor priority (those live in the work tree).
- **The dashboard is split along the folder semantics** — two read models:
  - **`docs/README.md` (thin map)** — current-BR pointer, folder tour, ID/minting
    rules, **BR lineage** summaries, **BR-level tombstones**.
  - **The active charter's Work tree** — the operational model: every WO with status
    and a one-line summary, the **dependency DAG** for open work (edges = hard input
    dependencies only; any node whose parents are done can start now, in its own
    worktree), and **WO-level tombstones** (superseded/discarded rows, ID + reason,
    citing the CL row that killed them; files are `git rm`'d — **there is no
    `deleted/` folder**, git history is the archive; full protocol in
    [§ Revoking a WO](#revoking-a-wo)).

## Worktree parallelism

Parallelism lives at the **WO level**, not the BR level: with one active BR per project
(invariant 8), the parallel units are the WOs under it. Parallel work runs in **git
worktrees** (`.worktree/<id-slug>/`, branch `wo/<nnn>-slug`), one worktree per independent
DAG node. Four rules keep it sane:

- Independence means **DAG-independence plus disjoint write-sets** — two worktrees may
  run concurrently, same FR or not, iff no hard edge connects them and their
  write-sets (code, evidence files, permanent rows/sentences) do not overlap. The FR
  is a **guardrail, not a lane**: it gives its WOs direction (the delta spec),
  acceptance (its S-deltas), and memory (its changelog) — never an execution slot; WO
  lifecycle, DAG, and dispatch belong to the BR's work tree.
- Invariant 8 is untouched: never two active BRs in one project. To run genuinely
  independent *initiatives* in parallel, split them into separate **projects**
  (separate `docs/`) — the single lineage is the price of one coherent audit trail
  per project.
- **Disjointness is a minting duty.** When minting several WOs under one FR, design
  their write-sets not to overlap; convergent conclusions (comparison verdicts,
  panels, consolidations) are factored into dedicated **join WOs** carrying hard
  edges from every input.
- Shared changelogs are **not** a serializer: CL rows land at merge, merges serialize,
  and renumbering on rebase is mechanical — the same contention class as charter
  work-tree row registration. The charter's work tree remains the highest-contention
  file; keep per-branch edits to it minimal and mechanical (one row per registration)
  so rebases stay trivial.

## Agent handoff

The event axis doubles as the cross-session handoff mechanism — the author agent and
the executing agent need not be the same, and usually aren't:

- The **writing agent** records what the owner said, clarifies it into the
  charter/FR/WO with enough detail that a cold agent can execute.
- The **executing agent** reads (in order): the permanent projections (current truth)
  → the owning BR charter + FRs (intent and deltas) → the WO (its task). It updates
  the WO checklist in place, lands the three-way duty on every merge, and keeps the
  dashboard true.
- **Session end = fold checkpoint**: nothing in the head, everything in the
  changelogs and projections. If a finding is durable but homeless, it goes to fleeting notes and
  gets promoted or expired — never silently lost.

## Templates

**BR charter** (`docs/<nnn>-<slug>/business-requirement.md` — the bundle folder is the
BR's identity; commit = `git mv docs/<nnn>-<slug> docs/committed/`):

```markdown
# BRnnn: <initiative title>
| state | planning | project | <project> | minted | YYYY-MM-DD | leadership decision | <one line + link> |

## Purpose / Necessity      ← why this, why now
## Definition               ← what "done" means in product terms
## Feature outline          ← the FR set at charter altitude
## Success criteria         ← checkable, gate-ready
## Work tree                ← every WO: status · one-line summary · WO tombstones · open-work DAG
## FRs                      ← links to feature-requirements/<nnn>-<title>.md
## CL                       ← | id | date | delta | rationale |   (append-only)
```

**FR** (`feature-requirements/<nnn>-<title>.md` in the bundle):

```markdown
# FRnnn: <feature title>
Inputs: BRnnn charter · UI spec <link, snapshot — input-not-SoT>
## Spec                     ← existing behavior → a delta against permanent docs, citing the sentences it changes;
##                            brand-new capability → a new spec. Never restate unchanged truth.
## S-deltas                 ← add Sxxx …, modify Syyy …, tombstone Szzz (reason)
## CL                       ← | id | date | delta | rationale |
```

**WO** (`work-orders/<nnn>-<title>.md` in the bundle; root = open, `done/` = finished):

```markdown
# WOnnn: <task title>
| owning BR | BRnnn (active; latest for a spec-conformant fix) | status | active | branch | wo/nnn-slug |

## Objective / Scope (in & out)
## Checklist                ← live; check items in place, keep as audit trail
## Execution log            ← the journey; outcomes go to CL rows, cited not copied
```

**CL row** — one line, four cells: `id · date · delta (from → to, supersedes CL-k if
any) · rationale`. If writing it takes longer than the change deserved, the format is
failing — trim the row, not the habit.

See also: [`documentation.md`](documentation.md) for the model these operations run
on, [`orbit-engineering.md`](orbit-engineering.md) for every gate referenced above.
