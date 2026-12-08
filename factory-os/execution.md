# Execution — running BRs, FRs, and Work Orders

> Last updated: 2026-12-08

## TL;DR

The day-to-day operating procedure of the event axis:

- A **BR** is minted from a leadership decision, planned into **FRs**, and executed
  through **WOs**.
- Each project defines how it verifies changes, including tests, static analysis,
  and checks run through CI/CD. Work orders follow that verification process.
- Every change passes **adversarial blind review (ABR)** before landing, and hygiene
  is swept **N + 1 times** — in every ABR round, and once more at landing.
- Every truth-changing merge carries the **changelog and fold duties**; the BR is
  **done** once its gate is checked.
- This guide also covers owner approvals, the dashboard, agent handoff, and
  BR, FR, and WO templates.

**Use this when:**
- starting an initiative (minting a BR) or a work item (opening a WO)
- closing out a BR (done gate) or deciding bugfix-vs-BR routing

**Don't use this for:**
- setting review scope, running ABR, or recording findings → [Adversarial blind review](review.md)
- preparing a change for push, merge, or cleanup → [Landing](landing.md)
- what the species *are* and the invariants → [`documentation.md`](documentation.md)
- orbit-based verification and promotion → [`orbit-engineering.md`](orbit-engineering.md)

## Table of Contents

| Phase | Section |
|-------|---------|
| 1. Lifecycle | [The BR lifecycle](#the-br-lifecycle) · [Minting](#minting-charter--ui-specs--frs) · [Active](#active-the-wo-loop) · [Adversarial blind review](review.md#adversarial-blind-review) · [The landing protocol](landing.md#the-landing-protocol) · [Post-merge cleanup](landing.md#post-merge-cleanup) · [Done](#the-done-gate) |
| 2. Work Orders | [WO mechanics](#wo-mechanics) · [Revoking a WO](#revoking-a-wo) · [Routing: BR or WO-only?](#routing-br-or-wo-only) |
| 3. Operations | [IDs & the dashboard](#ids--the-dashboard) · [Worktree parallelism](#worktree-parallelism) · [Owner approvals](#owner-approvals) · [Agent handoff](#agent-handoff) |
| 4. Reference | [Templates](#templates) |

## The BR lifecycle

```text
   leadership decision
          │ minted on the owner's word (mint proposal: charter, any FRs, UI specs)
          ▼
   ┌────────────┐    gate checked   ┌────────────┐
   │   active    │ ────────────────▶│    done    │
   │ (WO loop:   │                  │ (no new    │
   │  execute·   │                  │  scope;    │
   │  fold·gate) │                  │ docs/done/)│
   └────────────┘                  └────────────┘
   several BRs may be active at once · one main line · no abort
```

A BR has two states, like a WO: active, then done
([the terms](documentation.md#br--business-requirement)). Everything below is the
standard operating procedure for running it from mint to done.

## Minting: charter → UI specs → FRs

1. **Write the charter** in the mint proposal, from the leadership decision: purpose,
   definition, necessity, feature outline, and **success criteria** (the done gate checks
   them, so write them checkable). Open its CL (empty).
2. **Cross-functional pass**: FE/BE/design read the charter together. The designer
   produces **UI specs (HTML)** — stored as snapshots (raw/design import), always
   *input, never SoT*: when spec and design diverge later, the projection wins and
   the divergence gets a CL row, not a re-read of the HTML.
3. **Author the FRs** under the BR — one per feature, each a **delta spec** against
   the current permanent docs (never a restatement), each with its own empty
   changelog and, where the project keeps scenario tests, its **S-deltas**: the
   scenarios this feature adds/modifies/tombstones in the scenario projection.
4. **Mint on the owner's word.** The BR is `active` from then.

- **Early edits are cheap** — while nothing cites the charter yet, reshape it freely;
  once anything cites a BR-level row, the
  [cited-row rule](documentation.md#cl--the-changelog) applies.

## Active: the WO loop

The BR's working state. Repeat per work item:

```text
  mint WO ─▶ implement ─▶ verify ─▶ ABR ─▶ requirement change? ─▶ LAND THREE WAYS
              └ ends by moving the WO to done/ ─┘  (reviewed with everything else)
  (a WO,      (code +      (tests and  (review     1. CL row(s) in the owning
   under the   scenario     static      loop w/       BR/FR changelog — delta + rationale
   BR; plan +  specs for    analysis    hygiene    2. permanent docs edited in the
   checklist)  its S-       at the      sweep;        same motion, each changed
               deltas)      project's   approve       sentence citing BRnnn-FRnnn-CLnnn
                            cadence)    before     3. S-deltas landed in the
                                          landing)      scenario projection (if kept)

  WO plan change ─▶ BRnnn-WOnnn-CLnnn
  execution evidence ─▶ WO execution log
  review findings ─▶ reviews/<YYMMDD-HHMM>-review-<change-slug>.md (append-only rounds)
```

- **Project verification.** Record in one place what the project verifies,
  which checks run locally or in CI/CD, when they run, and which failures block
  progress. Work orders follow that process. [Orbit
  engineering](orbit-engineering.md) is one way to organize those checks.
  The **[review loop](review.md#adversarial-blind-review)** runs before landing. The
  orchestrator handles the [normal approvals](#owner-approvals) and brings the
  owner any specific decision that needs them.
- **The owner confirms implementation before the first commit.** From mint
  through implementation, keep the WO's changes uncommitted. Once the owner
  confirms the result, [consolidate the final reports](reporting.md#final-reports),
  run the [pre-flight checks](landing.md#the-landing-protocol), and commit by
  topic for the first review round
  ([a named commit](review.md#what-the-reviewer-sees--and-never-sees)).
  [Landing](landing.md#the-landing-protocol) finalizes those commits.
- **The three-way landing is one atomic duty** on every requirement-changing merge.
  Implementation-decision changes instead land through the WO CL and any technical
  projection in the same motion; a code-only conformance fix folds nothing.
- **An FR settles** when its acceptance is green (its S-deltas, where the project keeps
  a suite) and its permanent edits are folded and cited. Settled FRs are marked in the
  BR checklist; "all FRs settled" is the core done condition.

## Adversarial blind review

See [Adversarial blind review](review.md#adversarial-blind-review).

### Roles

See [Roles](review.md#roles).

### What the reviewer sees — and never sees

See [What the reviewer sees — and never sees](review.md#what-the-reviewer-sees--and-never-sees).

### The blind is the floor; scope is per change

See [The blind is the floor; scope is per change](review.md#the-blind-is-the-floor-scope-is-per-change).

### The round header: `Blinded:` and `Read:`

See [The round header: `Blinded:` and `Read:`](review.md#the-round-header-blinded-and-read).

### When the lines diverge

See [When the lines diverge](review.md#when-the-lines-diverge).

### Two records, no links

See [Two records, no links](review.md#two-records-no-links).

### Conduct

See [Conduct](review.md#conduct).

### The report

See [The report](review.md#the-report).

### The review loop and the escalation exception

See [The review loop and the escalation exception](review.md#the-review-loop-and-the-escalation-exception).

## The landing protocol

See [The landing protocol](landing.md#the-landing-protocol).

## Post-merge cleanup

See [Post-merge cleanup](landing.md#post-merge-cleanup).

## The done gate

All four must hold (invariant 5) — this is the BR's Definition of Done:

- [ ] **Every FR settled**, or dropped with a row that gives the reason (a new BR picks
      it up by citing that row).
- [ ] **Permanent reflected & cited** — no pending fold; a grep for this BR's citation
      path over `docs/permanent/` matches every claim the BR changed, and no planned
      change is missing. (Totality is procedural — this checkbox is where the
      procedure bites; see [coverage contracts](documentation.md#coverage-contracts--why-totality-is-load-bearing).)
- [ ] **Acceptance green.** The project's acceptance checks pass.
      If the project uses orbits, every scenario with a fidelity floor at or
      below the BR's target orbit passes. Scenarios above it are recorded as
      [verification debt](orbit-engineering.md#autonomy--the-orbit-gradient).
- [ ] **Success criteria** from the charter checked, honestly, item by item; each unmet
      one a BR-level CL row (what, why) that a new BR picks up by citing it.

Then: mark the BR `done`, `git mv` its bundle to `docs/done/`, and update the dashboard.
From then on its bundle is a frozen record, and the BR takes only fix-only WOs
([the terms](documentation.md#br--business-requirement)).

- **Stopping short is no separate step** — it is this same gate.

## WO mechanics

A **Work Order** is the **unit of work**:

- Lands through **one or more PRs**, typically one
  ([WO and PR](documentation.md#wo--work-order)). The unit the review and the landing
  protocol act on is the **change**, not the WO.
- Owns **implementation decisions and execution history** — never requirement
  truth or a duplicate snapshot of code.
- Anatomy: metadata · objective/scope · checklist · **CL** · **execution log**.
- Every WO starts with an **empty CL**.
- **New execution or scope means a new WO.** A new PR does not by itself: it belongs
  to the WO whose scope it lands.
- A finished WO changes **only to correct its own record**.
- **The PR that completes the WO moves its record to `done/`.** As the last
  step of implementing that PR, move the file, rebase its relative links one
  level, and update the charter's work-tree row and active-work DAG. The
  blind review covers that change. The reviewer's blind
  excludes work-order *content*, so it verifies the **rename** and that every reference to
  the new path **resolves**; it does not judge whether the close is truthful. That is the
  right coverage: the failure this prevents is a dangling link after a `done/` move.
- **The WO header carries no merge SHA.** It cannot — the SHA does not exist while the WO
  is being written, and requiring one forces a second PR whose only content is filling it
  in. Landing provenance lives in git and in the charter's work-tree row.

| Record | Holds |
|---|---|
| WO CL | objective/scope/plan/dependency/acceptance changes |
| Execution log | actions/evidence/experiments/failures/dead ends |

## Revoking a WO

A never-started WO with an empty CL may be **revoked** when evidence disqualifies it
or scope is cut:

1. **CL row in the parent requirement changelog** — the affected FR, or the BR for
   cross-FR work: the decision, its rationale, and any re-entry trigger
   ("re-evaluate when X ships"). This row is *the* record; everything else points here.
2. **Give the WO file to the owner for removal with `git rm`**, following the
   [owner-only deletion rule](landing.md#post-merge-cleanup). Git history is the archive.
3. **Tombstone row in the charter's work tree** — ID · title · date · one-line reason,
   citing the step-1 CL row. The tombstone is a pointer, not the record.
4. **Strike the FR's affected rows in place** — queue/candidate rows marked *revoked*
   with the CL citation, never removed, so the FR's carried-by set stays honest
   without the file.
5. **Fold as usual if truth moved** — a revocation that changes permanent claims
   (a candidate's tier, a verdict) triggers the normal three-way landing; one that
   only cuts planned work stops at steps 1–4.

- Once execution or a WO CL row exists, **preserve the file**: close or supersede
  it and mint a new WO for new implementation.
- A revoked number stays **burned** — WO numbers are never recycled or renumbered:
  creation order is the only thing they encode, and a gap in the sequence reads as
  "tombstone or void", both findable from the work tree.

## Routing: BR or WO-only?

The single discriminator, applied at intake:

```text
  What truth changes?
          │
          ├─ requirement ──▶ BR/FR CL + permanent fold + S-delta
          ├─ implementation decision ──▶ WO CL + technical fold
          └─ neither ──▶ code-only conformance fix; no row required

  Parent the WO:
          inside an active BR's scope ──▶ that BR
          a fix to a finished BR ───────▶ that BR, as a fix-only WO (it stays done)
          new scope ────────────────────▶ a new BR
```

- A substantive new requirement mints a new BR; a fix-only WO never adds scope.
- A WO never floats free of a BR.

## IDs & the dashboard

**The ID grammar** — numbers encode creation order only; dependency and priority
live in the work tree:

| Kind | Format | Scope | Example | Notes |
|---|---|---|---|---|
| BR | `BRnnn` | Numbered per project | `BR001` | Minted at creation; never recycled, never renumbered. Next = max(active bundles ∪ done/ ∪ BR tombstones) + 1 |
| FR | `BRnnn-FRnnn` | BR-local, starting at 001 | `feature-requirements/002-<slug>.md` = `BR001-FR002` | |
| WO | `BRnnn-WOnnn` | BR-local, starting at 001 | `work-orders/007-<slug>.md` = `BR001-WO007` | |
| CL row | `…-CLnnn` | Local per owning document | `BR001-CL002` · `BR001-FR002-CL005` · `BR001-WO007-CL003` | |

**Names** — a WO's worktree and branch share one name, `brnnn-wonnn-<slug>`, all
lowercase; a repo with several projects puts the project name first,
`<project>-brnnn-wonnn-<slug>`. `slug` is one to four English words, ASCII only, at
most 20 characters. The worktree is `.worktree/<name>/`, the branch is `<name>` with
no prefix, and the merge step saves the worktree's output to
`output/worktrees/<name>/`. Example: `br007-wo004-reset-token` for `BR007-WO004`, or
`app-br007-wo004-reset-token` in a repo where it belongs to the project `app`. The ID
part makes the name unique in the repo and easy to search; the slug tells people
which piece of work it is.

**The dashboard is split along the folder semantics** — two read models:

- **`docs/README.md` (thin map)** — current operational pointer, folder tour,
  ID/minting rules, a one-line summary per BR, **BR-level tombstones**.
- **Each BR's Work tree**, in its charter (a finished BR's gains a row for each fix-only
  WO):
  - every WO with status and a one-line summary;
  - the **dependency DAG** for active work — edges are hard input dependencies only;
    any node whose parents are done can start now, in its own worktree;
  - **WO-level tombstones** — superseded/discarded rows, ID + reason, citing the
    CL row that killed them; the owner removes the files — **there is no `deleted/`
    folder**, git history is the archive (full protocol in
    [§ Revoking a WO](#revoking-a-wo)).

## Worktree parallelism

WOs run in parallel **inside a BR and across BRs**, in **git worktrees**
(`.worktree/<name>/` on branch `<name>`; [Names](#ids--the-dashboard)), one worktree per independent DAG
node. Five rules keep it sane:

- **Independence means DAG-independence plus disjoint write-sets.**
  - Two worktrees may run concurrently, in the same FR or BR or not, iff no hard edge
    connects them and their write-sets (code, evidence files, permanent rows/sentences)
    do not overlap.
  - The FR gives its WOs direction (the delta spec), acceptance criteria
    (its S-deltas), and requirement history (its changelog). Each WO owns its
    implementation CL and execution log.
- **Several BRs may be active at once** (invariant 8).
  - When WOs of two BRs must touch the same permanent rows, each cites its own BR's
    CL row, and the second to land rebases and renumbers.
- **Disjointness is a minting duty.**
  - When minting several WOs under one FR, design their write-sets not to overlap.
  - Convergent conclusions (comparison verdicts, panels, consolidations) are
    factored into dedicated **join WOs** carrying hard edges from every input.
- **Shared changelogs are *not* a serializer.**
  - CL rows land at merge, merges serialize, and renumbering on rebase is
    mechanical — the same contention class as charter work-tree row registration.
  - The charter's work tree remains the highest-contention file; keep per-branch
    edits to it minimal and mechanical (one row per registration) so rebases stay
    trivial.
- **Every WO works in its own worktree.**
  - Always, even when it is the only active WO: the main checkout carries no WO's
    work. One way for every WO is simpler than a rule that changes with the count.
  - One worktree = one branch = one PR. A WO usually lands in one PR; if it needs
    another, it opens another worktree with a new slug. Two WOs never share a worktree.
  - The agent assigned the WO creates and prepares its worktree. Its session
    runs in the main checkout and its work happens in the worktree. The worktree
    and the branch are removed at the merge, on the owner's "merge" word
    ([`landing.md`, step 7](landing.md#the-landing-protocol)).
  - **Nothing in the worktree links into the main checkout.** The main checkout's
    git-ignored state is read-only by default: the agent reads it by absolute path,
    or copies in only the inputs a tool needs. Writes stay in the worktree by default.
    Some cases may need to write to a shared area in the main checkout.
  - **Before removing the worktree, saving its outputs is required:** its output
    directory is the single ignored `output/` at the worktree root. Move it, if
    present, to the main checkout's `output/worktrees/<branch>/`;
    if that destination already exists, stop and ask the owner. Other ignored files (caches, for example) go with the worktree. Then the
    worktree is removed with `git worktree remove`, without `--force`, at the merge.
    The command deletes ignored files without a warning. SF's
    [merge script](../scripts/README.md#merge-script) does both, in this order.
  - The main checkout ignores the worktree folder.

## Owner approvals

Normal work has four owner approvals. The orchestrator handles these with the
owner and briefs them whenever a decision needs their judgment.

| Approval | What the owner decides |
|---|---|
| Mint | Approve the proposal so the work order can be created. |
| Implementation | Review the result through as many rounds as needed. The owner's final confirmation allows the first review commit. |
| Push | Approve the push proposal, including the commits and drafted PR text. |
| Merge | Authorize the squash merge and deletion of that PR's feature branch through the [merge command](landing.md#the-landing-protocol). The owner can authorize push and merge separately or together. |

```text
  Ⓗ mint             owner approves the work order
  Ⓗ implementation   implement ─▶ review with owner (as many rounds as needed) ─▶ final confirmation
     blind review    commit ─▶ record scope ─▶ review to approve
     landing         sync ─▶ finalize commits ─▶ final hygiene check ─▶ push proposal
  Ⓗ push             owner authorizes push ─▶ push and open PR
  Ⓗ merge            owner authorizes merge ─▶ squash merge and delete the PR branch ─▶ verify
```

The blind reviewer gives the verdict. When the reviewer approves, landing
preparation can start. If an issue at any phase needs the owner's decision or
approval, the orchestrator sends a brief with the facts and asks directly.
Pause the affected work until the owner decides.

When a work order spans a submodule and superproject, use one implementation
confirmation and one blind review, with a separate diff and hygiene check
for each repository. Land the innermost submodule first. After its approved
push and merge, the superproject can pin the published submodule commit and
proceed through its own push and merge approvals. The work order, review
record, and CL rows live in the superproject. Software Factory's own submodule
workflow is defined in [how-to-use.md](../how-to-use.md).

## Agent handoff

The event axis doubles as the cross-session handoff mechanism — the author agent and
the executing agent need not be the same, and usually aren't:

- The **writing agent** records what the owner said, clarifying it into the
  charter/FR/WO with enough detail that a cold agent can execute.
- The **executing agent** reads, in order: ① the permanent projections (current
  truth) → ② the owning BR charter + FRs (intent and deltas) → ③ the WO (its
  task). It updates the WO checklist and CL, keeps evidence in the execution log,
  lands the three-way duty on requirement-changing merges, and keeps the
  dashboard true.
- **Session end = fold checkpoint** — nothing in the head, everything in the
  changelogs and projections. A durable but homeless finding goes to fleeting
  notes and gets promoted or expired — never silently lost.

## Templates

**BR charter** (`docs/<nnn>-<slug>/business-requirement.md` — the bundle folder is the
BR's identity; done = `git mv docs/<nnn>-<slug> docs/done/`):

```markdown
# BRnnn: <initiative title>
| state | active | project | <project> | minted | YYYY-MM-DD | leadership decision | <one line + link> |

## Purpose / Necessity      ← why this, why now
## Definition               ← what "done" means in product terms
## Feature outline          ← the FR set at charter altitude
## Success criteria         ← checkable, gate-ready
## Work tree                ← every WO: status · one-line summary · WO tombstones · active-work DAG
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

**WO** (`work-orders/<nnn>-<title>.md` in the bundle; root = active, `done/` = **the
implementer considers the work finished**). **Read landing from git, not the folder** —
`done/` on a branch is the implementer's *claim*; `done/` on the trunk is the landed
*fact*. The folder never encodes landing, because the branch state already does:

```markdown
# WOnnn: <task title>
| owning BR | BRnnn (active; or done, for a fix-only WO) | status | active | branch | brnnn-wonnn-slug |

## Objective / Scope (in & out)
## Checklist                ← live; check items in place, keep as audit trail
## CL                       ← | id | date | delta | rationale |
## Execution log            ← actions, evidence, experiments, failures, dead ends
```

**CL row** — one line, four cells: `id · date · delta (from → to, supersedes CL-k if
any) · rationale`. If writing it takes longer than the change deserved, the format is
failing — trim the row, not the habit.

The [review templates](review.md#review-templates) cover the reviewer kickoff
prompt and the review record.

See also: [`documentation.md`](documentation.md) for the model these operations run
on, [`orbit-engineering.md`](orbit-engineering.md) for every gate referenced above.
