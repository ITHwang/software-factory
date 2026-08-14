# Execution — running BRs, FRs, and Work Orders

> Last updated: 2026-08-14

## TL;DR

The day-to-day operating procedure of the event axis:

- A **BR** is minted from a leadership decision, planned into **FRs**, and executed
  through **WOs**.
- Every change passes **adversarial blind review (ABR)** before landing, and hygiene
  is swept **twice** — in ABR, again at landing.
- Every truth-changing merge carries the **changelog and fold duties**; the BR is
  finally **committed** through its gate.
- Also here: the post-merge cleanup, the harness dial, the dashboard spec, the
  agent-handoff protocol, and templates.

**Use this when:**
- starting an initiative (minting a BR) or a work item (opening a WO)
- reviewing a WO's changes before landing (ABR incl. hygiene sweep)
- merging any PR — the three-way landing checklist and post-merge cleanup live here
- closing out a BR (commit gate) or deciding bugfix-vs-BR routing

**Don't use this for:**
- what the species *are* and the invariants → [`documentation.md`](documentation.md)
- test levels and promotion gates → [`orbit-engineering.md`](orbit-engineering.md)

## Table of Contents

| Phase | Section |
|-------|---------|
| 1. Lifecycle | [The BR lifecycle](#the-br-lifecycle) · [Planning](#planning-charter--ui-specs--frs) · [Active](#active-the-wo-loop) · [Adversarial blind review](#adversarial-blind-review) · [The landing protocol](#the-landing-protocol) · [Post-merge cleanup](#post-merge-cleanup) · [Commit](#the-commit-gate) · [Early-stop](#early-stop) · [The amend window](#the-amend-window) |
| 2. Work Orders | [WO mechanics](#wo-mechanics) · [Revoking a WO](#revoking-a-wo) · [Routing: BR or WO-only?](#routing-br-or-wo-only) |
| 3. Operations | [IDs & the dashboard](#ids--the-dashboard) · [Worktree parallelism](#worktree-parallelism) · [The harness dial](#the-harness-dial) · [Agent handoff](#agent-handoff) |
| 4. Reference | [Templates](#templates) |

## The BR lifecycle

```text
   leadership decision
          │ mint
          ▼
   ┌────────────┐     FRs authored,     ┌────────────┐    gate passes    ┌────────────┐
   │  planning   │ ──  UI specs in  ──▶ │   active    │ ────────────────▶│ committed  │
   │ (charter +  │                      │ (WO loop:   │                  │ (sealed    │
   │  FR set)    │                      │  execute·   │   early-stop:    │  commit on │
   └────────────┘                      │  fold·gate) │   reduced-scope  │  project   │
                                        └────────────┘   commit, same   │  lineage)  │
                                                          door ────────▶ └────────────┘
   at most ONE active BR per project · no abort state · HEAD-only gap amendments
```

A BR is **one commit in preparation** on its project's single requirement lineage
([model](documentation.md#br--business-requirement)); everything below is the
standard operating procedure for moving it through its three states.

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

- **Planning edits are cheap** — while nothing cites the charter yet, reshape
  freely; once FRs (or anything else) cite BR-level rows, the cited-row rule
  already applies.

## Active: the WO loop

The BR's working state. Repeat per work item:

```text
  open WO ─▶ implement ─▶ orbit gates ─▶ ABR ─▶ requirement change? ─▶ LAND THREE WAYS
  (a WO,      (code +      (orbit 0      (review     1. CL row(s) in the owning
   under the   scenario     every save,   loop w/       BR/FR changelog — delta + rationale
   BR; plan +  specs for    orbit 1 on    hygiene    2. permanent docs edited in the
   checklist)  its S-       the PR —      sweep;        same motion, each changed
               deltas)      see orbit-    approve       sentence citing BRnnn-FRnnn-CLnnn
                            engineering)  before     3. S-deltas landed in the
                                          landing)      scenario projection

  WO plan change ─▶ BRnnn-WOnnn-CLnnn
  execution evidence ─▶ WO execution log
  review findings ─▶ reviews/<YYMMDD-HHMM>-review-<change-slug>.md (append-only rounds)
```

- **One process, two inner loops** — a WO runs from mint to merge holding the
  **orbit loop** inside implementation (orbit 0 every save, orbit 1 on the PR —
  [`orbit-engineering.md`](orbit-engineering.md)) and the
  **[review loop](#adversarial-blind-review)** before landing. The owner gates the
  phase boundaries ([harness dial](#the-harness-dial)), never a loop's inner rounds.
- **The three-way landing is one atomic duty** on every requirement-changing merge.
  Implementation-decision changes instead land through the WO CL and any technical
  projection in the same motion; a code-only conformance fix folds nothing.
- **An FR settles** when its S-deltas are all green in the suite and its permanent
  edits are folded and cited. Settled FRs are marked in the BR checklist; "all FRs
  settled" is the core commit condition.

## Adversarial blind review

Every change is reviewed **before landing** by a reviewer that is **blind to the
implementation story and adversarial toward its result**: it judges the artifact
against the requirements, never against the implementer's narrative, and it starts
from the assumption that defects exist and is tasked with finding them.

### Roles

| role | who | duty |
|------|-----|------|
| implementer | the main agent | implement · fix findings · land · clean up |
| reviewer | an isolated agent, fresh context | find defects · hygiene sweep · verdict |
| owner | the human | approve every gate ([harness dial](#the-harness-dial)) · merge |

### What the reviewer sees — and never sees

**The standard set:**

1. **The diff**, with every work-order path mechanically excluded:
   `git diff <base> -- . ':(exclude)docs/**/work-orders/**'`.
   - For the tracked diff the pathspec is the guarantee — blindness by
     construction, not by discipline.
   - `git diff` never shows **untracked** files: list them with
     `git status --porcelain` and read each directly, skipping work-order paths —
     for untracked files the skip *is* discipline, the one spot construction
     cannot cover.
   - In a multi-repo WO, generate the diff and the listing **in each repo** — a
     superproject diff shows a submodule change only as a pointer bump.
2. **Related source** — whatever repository code the diff touches or depends on.
3. **The requirements layer** — the BR charter, its FRs, and the permanent
   projections **this change does not touch**.
   - `docs/permanent/` is not uniform: requirement projections, mechanism docs,
     and results/evidence narratives all live there.
   - Whether a doc is trusted reference or artifact under review is decided by the
     **diff, not the folder**: a projection this change writes or edits carries no
     more authority than the code beside it, however settled its prose sounds.
4. **Review history** — the bundle's `reviews/` folder and committed bundles'
   (`docs/committed/*/reviews/`): how this project reviews — the patterns, the
   strictness, the security emphases, the owner's accumulated review sense.

**What it never sees:**

- Any `work-orders/` path — never open one.
- The implementer's session — approach, decisions, reasoning.
- The blind is **content-level, not existence-level**: WO IDs legitimately appear
  in charters and dashboards; what stays dark is the implementation narrative.

### The blind is the floor; scope is per change

- **The floor**: the two exclusions above are mechanical and always hold.
- **Everything else about the reviewer's context is the implementer's judgment**,
  composed per change so the review is fair — an artifact that *states* its own
  conclusions may need the raw evidence read first; a documentation change may put
  files in `docs/permanent/` that are the artifact under review rather than the
  reference layer to trust. Composing that context is part of running the review
  well.
- **The scope is what the Ⓗ ABR gate approves**: because the right answer differs
  per change, the implementer proposes the scope with the change in hand, before
  any reviewer is spawned; the owner approves or retunes it there.
- That is the existing phase boundary carrying an agenda, **not a new gate** —
  once it opens, the loop runs with no interrupts inside it (one exception:
  [escalation](#the-review-loop-and-the-escalation-exception)).

### The round header: `Blinded:` and `Read:`

The round header records the scope in two lines, written by different parties, in
the order they happen:

- **`Blinded:` comes first** — the blind is set at the gate, before anything is
  read. It is the **implementer's** declaration, written as paths or globs
  (`docs/**/work-orders/**`), plus anything further held back.
- **`Read:` is the reviewer's own** enumeration of what it actually opened — plain
  file paths are fine; a glob is optional compression for when it says the same
  thing more clearly and concisely (`docs/permanent/br002-*.md` rather than
  sixteen filenames).
- **Path form on both lines is what makes the check mechanical**: a contradiction
  is an entry on `Read:` that falls inside an entry on `Blinded:`, not a
  judgement call.
- **The one member that is not a path stays named as itself** —
  `implementer-session` — because dressing it as a path would imply a check that
  cannot be run.
- **Both lines describe the reviewer**, which is what makes a contradiction
  between them legible at a glance rather than needing translation.
- **Neither party writes the other's line** — that is the point: a `Read:` that
  contradicts `Blinded:` shows a breach with nobody policing one, and a source
  nobody thought to hand over is legible as an absence rather than invisible.
- The review file is **append-only and seals with its BR**, so a later reader can
  tell what each finding was made against — and read a *missing* finding against
  what was in view.

### When the lines diverge

A divergence between the two is **never edited away** — the header is append-only
like everything else, and the next round fixes the review, not the record:

| Divergence | Meaning | Next round |
|---|---|---|
| `Read:` fell short of what was offered | **Coverage gap** | The scope redirects at the gate |
| `Read:` reaches something `Blinded:` named | **The blind broke** for that round — its findings stand as written but cannot be repaired by a corrected header | Runs with a **fresh reviewer** |

### Two records, no links

- `work-orders/` is the **implementer's** record; `reviews/` is the **reviewer's**.
- They are siblings at folder level so the context isolation is **physical** — the
  reviewer reads its own lineage without ever touching the excluded path.
- A review file is **never matched to a work order**: no shared IDs, no
  cross-citations in either direction; its `<change-slug>` is descriptive, never a
  WO ID or slug.
- Matching them would recreate the exact coupling the blind exists to prevent.

### Conduct

- **Focus**: correctness · requirement compliance · bugs · edge cases · performance ·
  security · maintainability. Use any built-in review, security-analysis, or
  repository-analysis capability the environment provides.
- **Cheap falsification allowed** — unit tests, lint, type checks, imports, small
  scripts; never expensive reruns (full experiment ladders, long benchmarks).
- **Read-only mandate** — never modify the implementation; only report. The
  reviewer's sole write is its report.
- **Hygiene sweep included** — every round ends with the sweep, in order:
  ① secrets & credentials (keys, tokens, connection strings, private endpoints)
  ② large files (datasets, binaries, build artifacts) ③ unintended files
  (`.DS_Store`, scratch files, logs). An *approve* requires a clean sweep; a hit is
  an ordinary finding, handled inside the loop. This is the **first of two
  passes** — the lander re-runs the sweep at landing.

### The report

Lives in the owning bundle at `reviews/<YYMMDD-HHMM>-review-<change-slug>.md`:

- **Date-prefixed** (`YYMMDD-HHMM`) — the one deliberate exception to `nnn-`
  numbering, because chronology is how review history is read.
- **One file per review loop; one row per finding** — severity · `file:line` ·
  the requirement implicated · the concrete failure scenario — closed by a round
  verdict: **approve** or **request-changes**.
- **Append-only** — each round appends a section; earlier rounds are never edited,
  so the history stays transparent.
- **Never deleted** — it seals with its BR.
- Findings that expose requirement gaps **promote to CL rows** citing the review.

### The review loop and the escalation exception

```text
  Ⓗ ABR gate (scope approved)
        │
        ▼
    round N: review + hygiene sweep ──▶ verdict
        ▲                                 │
        │                        ┌────────┴─────────────┐
        │                 request-changes        approve (clean sweep)
        │                        │                      │
        │                implementer fixes              ▼
        │                        │              Ⓗ owner accepts ──▶ landing
        └── same reviewer ◀──────┘
            re-reviews the new diff (round N+1)

    exception: a finding that is the OWNER's decision ─▶ HOLD the loop
               ─▶ Ⓗ owner re-affirms / re-decides ─▶ resume
```

- On **request-changes** the implementer fixes and the **same reviewer** re-reviews
  the new diff, appending round N to the same file — its context holds only its
  reviews, so blindness survives the rounds.
- The loop is **autonomous, no owner gate inside** (one exception, below); it
  exits only on **approve**, which the owner then accepts.

**The escalation exception — a finding that belongs to the owner holds the loop.**

- The loop's autonomy covers defects in the **implementer's artifacts** — that is
  what "the implementer fixes" means.
- A finding that instead **falsifies the premises of a recorded owner ruling** —
  or whose repair would re-ground an owner decision, change an accepted risk's
  factual base, or otherwise make a choice only the owner can make — is **not
  foldable**: repairing it in place leaves the record claiming the owner decided
  on facts the owner never saw, and an accepted risk re-grounded without the owner
  is indistinguishable from an edit nobody approved.
- **The protocol**: the implementer **holds the loop** → takes the corrected facts
  to the owner as a decision (re-affirm on the corrected base, or re-decide) →
  resumes only after the owner's word → the fold row records the escalation with
  the ruling quoted.
- **The trigger is ownership of the decision, not severity**: a decision-class
  finding (in practice usually a major) holds the loop; every other finding —
  including majors that leave all owner decisions intact, and all minors and
  nits — folds autonomously and reaches the owner as the review trail after the
  verdict.

## The landing protocol

Landing begins only after the review verdict is **approve** (hygiene sweep clean)
and the owner accepts it at the current [harness level](#the-harness-dial). Every
PR then lands through the same standing sequence — reconciliation is the
**lander's duty, automated**; it does not route through the owner:

1. **Sync** — rebase on the latest remote main; resolve conflicts *and*
   inconsistencies across code and documents: CL renumbering plus every citation path
   that references the moved rows, dashboard/work-tree rows, links.
2. **Hygiene re-check** — re-run the [ABR hygiene sweep](#adversarial-blind-review)
   (secrets/credentials → large files → unintended files), the **second pass**:
   rebase and commit organization can introduce files ABR never saw.
3. **Atomic commits** — organize the changes into atomic commits by concern/domain.
4. **PR** — open with a clear summary. The description carries the **landing
   report**: the base sha synced against, the three sweep results, and the
   commit-by-concern plan. This is the second pass's evidence line — the mirror
   of ABR's in-report sweep record — making landing compliance visible at the
   merge gate; a PR without it is not ready for that gate.

**The boundary** — what step 1 may fix on its own:

| Conflict class | Examples | Handling |
|---|---|---|
| **Mechanical** | numbering, citations, registration rows, links, formatting | Auto-fixed by the lander |
| **Semantic** | two WOs' landed claims genuinely contradicting in permanent | **Escalates to the owner** and lands as a CL row — silently reconciling *meaning* is forbidden: an unreviewed truth change, the exact failure mode this system exists to prevent |

- Together with the minting duty ([§ Worktree parallelism](#worktree-parallelism))
  this completes the concurrency model: **prevention at minting, mechanical
  reconciliation at landing, owner attention reserved for judgment.**

## Post-merge cleanup

Triggered by the owner's merge signal. The lander closes its own loop:

1. **Fast-forward** local main to the latest remote main.
2. **Prune** stale remote-tracking branches (`git fetch --prune`).
3. **Remove** the merged work — worktree runs: `git worktree remove` then
   `git branch -d`; branch-only runs: `git branch -d` alone. Git commands only —
   never `rm -rf`.
4. **Verify & report** — repository state, any remaining active worktrees or
   branches, and any expected follow-up merge conflicts.

## The commit gate

All four must hold (invariant 5) — this is the BR's Definition of Done:

- [ ] **All FRs settled** (or explicitly dropped via early-stop rows).
- [ ] **Permanent reflected & cited** — no pending fold; a grep for this BR's citation
      path over `docs/permanent/` matches every claim the BR changed, and no planned
      change is missing. (Totality is procedural — this checkbox is where the
      procedure bites; see [coverage contracts](documentation.md#coverage-contracts--why-totality-is-load-bearing).)
- [ ] **Scenario suite green** at the BR's target orbit, where the project keeps a
      suite — i.e. every scenario whose **fidelity floor ≤ the target orbit** passes;
      scenarios floored above it are **visible debt** (the debt check), not a blocked
      gate ([`orbit-engineering.md`](orbit-engineering.md#autonomy--the-orbit-gradient)).
      A project without a suite satisfies this box vacuously (see
      [`documentation.md`](documentation.md) § Feature docs on the optional
      product-side layer).
- [ ] **Success criteria** from the charter checked, honestly, item by item.

Then: mark the BR `committed`, seal its BR/FR changelogs, move the bundle to
`committed/`, and update the dashboard. Committed HEAD retains only the narrow amend
window below.

## Early-stop

There is **no abort** — an active BR's work has already merged into code and
projections and cannot be unwound. To stop early:

1. Record one BR-level CL row: the decision to stop, the reason, the scope cut.
2. For each unfinished FR, a row marking it *dropped/deferred* (these rows are where a
   future BR will pick up the thread — cite them when it does).
3. Run the same commit gate on the **reduced scope** (the fold and suite must be
   green for what *did* land), and commit.

- An early-stopped BR is a normal, honest commit with a smaller diff — not a
  failure state the system needs special machinery for.

## The amend window

Between BRs (no active BR in the project), HEAD may be amended for issue/bugfix-grade
corrections that genuinely belong to the just-committed BR. Its state remains
`committed` and its bundle stays in `docs/committed/`.

| Allowed | Forbidden |
|---|---|
| Appending clarification rows | Changing the meaning of any **already-cited** row — new superseding row instead |
| Fixing errors in *uncited* rows | Reopening scope — new BR instead |
| Completing a fold the gate should have caught | Amending anything older than HEAD — never |
| Adding maintenance WOs | |

```text
maintenance
    ├─ active BR exists ──▶ add WO there
    └─ no active BR ──────▶ amend committed HEAD in place
```

- Requirement maintenance writes BR/FR CL rows.
- Implementation-only maintenance writes only WO CL rows and any corresponding
  technical projection.
- A code-only conformance fix may need no row when neither declared requirements
  nor implementation decisions move.

## WO mechanics

A **Work Order** is the **unit of work**:

- Maps to **0, 1, or many PRs** — never defined as "PR-sized."
- Owns **implementation decisions and execution history** — never requirement
  truth or a duplicate snapshot of code.
- Anatomy: metadata · objective/scope · checklist · **CL** · **execution log**.
- Every WO starts with an **empty CL**.
- **New PR, execution, or scope means a new WO.**
- A completed WO may be amended **only to correct its existing record**.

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
2. **`git rm` the WO file** — git history is the archive; no `deleted/` folder.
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
          active BR exists ──▶ active BR
          no active BR ──────▶ committed HEAD, amended in place
```

- A substantive new requirement still mints a BR; the amend window is not a way to
  reopen scope.
- A WO never floats free of the lineage.

## IDs & the dashboard

**The ID grammar** — numbers encode creation order only; dependency and priority
live in the work tree:

| Kind | Format | Scope | Example | Notes |
|---|---|---|---|---|
| BR | `BRnnn` | Sequential per project | `BR001` | Minted at creation; never recycled, never renumbered. Next = max(bundle ∪ committed ∪ BR tombstones) + 1 |
| FR | `BRnnn-FRnnn` | BR-local, starting at 001 | `feature-requirements/002-<slug>.md` = `BR001-FR002` | |
| WO | `BRnnn-WOnnn` | BR-local, starting at 001 | `work-orders/007-<slug>.md` = `BR001-WO007` | |
| CL row | `…-CLnnn` | Local per owning document | `BR001-CL002` · `BR001-FR002-CL005` · `BR001-WO007-CL003` | |

**The dashboard is split along the folder semantics** — two read models:

- **`docs/README.md` (thin map)** — current operational pointer, folder tour,
  ID/minting rules, **BR lineage** summaries, **BR-level tombstones**.
- **The operational Work tree** — the active charter's normally, or committed
  HEAD's during gap maintenance:
  - every WO with status and a one-line summary;
  - the **dependency DAG** for open work — edges are hard input dependencies only;
    any node whose parents are done can start now, in its own worktree;
  - **WO-level tombstones** — superseded/discarded rows, ID + reason, citing the
    CL row that killed them; files are `git rm`'d — **there is no `deleted/`
    folder**, git history is the archive (full protocol in
    [§ Revoking a WO](#revoking-a-wo)).

```text
active BR                ──▶ its Work tree
gap + HEAD maintenance   ──▶ committed HEAD's Work tree
gap + no maintenance     ──▶ no operational Work tree
```

## Worktree parallelism

Parallelism lives at the **WO level**, not the BR level: WOs normally run under the
active BR (the only exception is committed-HEAD maintenance during a gap), in
**git worktrees** (`.worktree/<id-slug>/`, branch `wo/<nnn>-slug`), one worktree
per independent DAG node. Four rules keep it sane:

- **Independence means DAG-independence plus disjoint write-sets.**
  - Two worktrees may run concurrently, same FR or not, iff no hard edge connects
    them and their write-sets (code, evidence files, permanent rows/sentences) do
    not overlap.
  - The FR is a **guardrail, not a lane**: it gives its WOs direction (the delta
    spec), acceptance (its S-deltas), and requirement memory (its changelog) —
    never an execution slot; each WO owns its implementation CL and execution log.
- **Invariant 8 is untouched: never two active BRs in one project.**
  - To run genuinely independent *initiatives* in parallel, split them into
    separate **projects** (separate `docs/`) — the single lineage is the price of
    one coherent audit trail per project.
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

## The harness dial

The transition harness, while the process is young:

- **Every boundary drawn with a Ⓗ below is owner-gated** — approval before the
  next phase starts, and again on the reviewer's approval before it sticks.
- **Gates sit between phases, never inside a loop** — the orbit loop
  (implementation) and the review loop run without human interrupts.
- **Landing and cleanup stay ungated implementer phases** — they begin the moment
  their preceding gate opens, and "merged" is the owner's own act.
- **At each gate the owner can retune the next phase's focus and strictness** —
  that tuning is the point of the gates.

```text
  Ⓗ = owner approval gate

  Ⓗ mint WO
  Ⓗ implement          (orbit loop — no gates inside)
  Ⓗ ABR                (approve scope, then loop — no gates inside; hygiene pass 1 of 2, every round)
  Ⓗ accept approval
     landing            sync ─▶ hygiene re-check (2nd pass) ─▶ atomic commits ─▶ PR
  Ⓗ merged
     cleanup            ff main ─▶ prune ─▶ drop worktree + branch ─▶ verify & report

  today: ALL boundary gates on · relaxing a gate = turning the dial, not a rewrite
```

When the repo has **submodules** (software-factory excluded — it lands by its own
law, [`how-to-use.md`](../how-to-use.md)):

- The change stays **one WO with one ABR**.
- The landing tail **repeats per repo, innermost submodule first** — each repo
  fully lands, merges, and cleans up before the next starts, because the
  superproject's pointer may only reference a **published** submodule commit
  (with squash merges, that SHA exists only after the merge).
- All records — WO, review file, CL rows — live in the **superproject**;
  submodules carry no `docs/` of their own.

```text
  Ⓗ mint WO
  Ⓗ implement          (all repos, same WO)
  Ⓗ ABR                (approve scope, then one review loop — filtered diff and
                        hygiene sweep PER repo; no gates inside)
  Ⓗ accept approval
     landing            submodule: sync ─▶ hygiene re-check ─▶ atomic commits ─▶ PR
  Ⓗ merged              (submodule)
     cleanup            submodule: ff ─▶ prune ─▶ drop branch ─▶ verify
     landing            superproject: sync incl. pointer bump to the published
                        submodule SHA ─▶ hygiene re-check ─▶ atomic commits ─▶ PR
  Ⓗ merged              (superproject)
     cleanup            superproject: ff ─▶ prune ─▶ drop worktree + branch ─▶ verify
```

The dial itself:

- **Per project and per gate.**
- While the gates bracketing landing are on (accept approval before it, merged
  after it), they **supersede** the landing protocol's "automated, does not route
  through the owner" clause — landing still runs ungated inside, but it no longer
  starts or sticks without the owner.
- As the process proves itself, gates come off and **automation is the default
  again**.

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
| owning BR | BRnnn (active; committed HEAD during gap maintenance) | status | active | branch | wo/nnn-slug |

## Objective / Scope (in & out)
## Checklist                ← live; check items in place, keep as audit trail
## CL                       ← | id | date | delta | rationale |
## Execution log            ← actions, evidence, experiments, failures, dead ends
```

**CL row** — one line, four cells: `id · date · delta (from → to, supersedes CL-k if
any) · rationale`. If writing it takes longer than the change deserved, the format is
failing — trim the row, not the habit.

**Reviewer kickoff prompt** (spawn an isolated agent — it must carry none of the
implementer's context):

```text
Perform an adversarial blind review (ABR) of the implementation. Assume defects
exist.

Your standard set — the Scope line below may narrow or widen it:
1. this diff (work-order paths excluded):
   git diff <base> -- . ':(exclude)docs/**/work-orders/**'
   plus untracked files — git diff never shows them: list them with
   git status --porcelain and read each directly (skip work-orders/ paths).
   In a multi-repo change run BOTH commands in EACH repo: a superproject diff
   shows a submodule only as a pointer bump.
2. related source code in the repository
3. the requirements layer: the BR charter, its FRs, and the permanent
   projections THIS CHANGE DOES NOT TOUCH. A projection the change writes or
   edits is artifact under review, not reference to trust — the diff decides,
   not the folder.
4. review history: the bundle's reviews/ and docs/committed/*/reviews/
Never open any work-orders/ path. You have no access to how this was implemented.

Use any built-in review, security analysis, or repository analysis capabilities
available in your environment.

Focus on: correctness, requirement compliance, bugs, edge cases, performance,
security, maintainability.

Cheap falsification is allowed (unit tests, lint, type checks, imports, small
scripts); expensive reruns are not.

Each round, also run the hygiene sweep: secrets/credentials, large files,
unintended files (e.g. .DS_Store). An approve requires a clean sweep.

Scope for this review: <the blinded globs — `docs/**/work-orders/**` and
`implementer-session` at minimum — plus what to read first and what is the
artifact rather than the reference layer>. Put the globs on the round header's
Blinded: line. On Read:, enumerate what you
actually opened — paths, or globs where they are clearer and more concise.

Do not modify the implementation. Only report findings: append a round section
to the review file reviews/<YYMMDD-HHMM>-review-<change-slug>.md — one row per
finding (severity · file:line · requirement implicated · concrete failure
scenario) — never edit earlier rounds, and end with a verdict:
approve / request-changes.
```

**Review report** (`reviews/<YYMMDD-HHMM>-review-<change-slug>.md` in the bundle — one
file per review loop, append-only, never deleted, no WO links):

```markdown
# Review: <change title>

## Round N — YYYY-MM-DD — verdict: approve | request-changes
Blinded: docs/**/work-orders/** · implementer-session [+ <further globs>]
Read: <paths or globs you actually opened, e.g. docs/permanent/br002-*.md · src/**>
| # | severity | where | requirement | failure scenario |
|---|----------|-------|-------------|------------------|
| 1 | blocker / major / minor | file:line | BRnnn-FRnnn | what breaks, concretely |

Hygiene sweep: [ ] secrets/credentials · [ ] large files · [ ] unintended files
```

See also: [`documentation.md`](documentation.md) for the model these operations run
on, [`orbit-engineering.md`](orbit-engineering.md) for every gate referenced above.
