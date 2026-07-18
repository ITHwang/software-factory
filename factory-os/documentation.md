# Documentation — the Factory OS data model

> Last updated: 2026-07-18

## TL;DR

The document species of a Factory OS project — **BR · FR · CL · S · WO · permanent** —
and the invariants that connect them: requirements live as an **append-only event
stream**, current truth lives as **projections** edited in the same motion, and every
changed sentence **cites its provenance path**.

**Use this when:**
- deciding *where* a new fact, decision, spec, or test belongs
- writing or reviewing a change that touches any `docs/` document
- writing or restructuring any `README.md` (the reading spine + three-README rules)
- onboarding: you need to know what each document kind is authoritative for

**Don't use this for:**
- day-to-day BR/WO operations (minting, gates, templates) → [`execution.md`](execution.md)
- test levels and promotion gates → [`orbit-engineering.md`](orbit-engineering.md)

## Table of Contents

| Phase | Section |
|-------|---------|
| 1. Model | [The two axes](#the-two-axes) · [The species](#the-species) |
| 2. Species detail | [BR](#br--business-requirement) · [FR](#fr--feature-requirement) · [CL](#cl--the-changelog) · [S](#s--scenario-tests) · [WO](#wo--work-order) · [Permanent](#permanent-docs--projections) |
| 3. Wiring | [Citations & the two dependency graphs](#citations--the-two-dependency-graphs) · [Coverage contracts](#coverage-contracts--why-totality-is-load-bearing) |
| 4. Law | [Invariants](#invariants) · [Folder semantics](#folder-semantics) · [Entrypoints — the reading spine](#entrypoints--readmes--the-reading-spine) |
| 5. Grounding | [Worked example: one feature, end to end](#worked-example-one-feature-end-to-end) |

## The two axes

Every document in the product archive lives on exactly one of two axes:

```text
  EVENT AXIS (append-only)                 STATE AXIS (in-place)
  "what happened, in order, and why"       "what is true right now"

  leadership decision                      docs/permanent/
    └─ BR001 ██████████ committed            ├─ strategy / concept docs
    └─ BR002 ██████████ committed            ├─ feature-spec docs
    └─ BR003 ████████░░ active ──────────▶   ├─ scenario doc
         │   (changelogs accumulating) fold  └─ registries, contracts, ADRs
         ├─ FR001 (its changelog)    (continuous,
         ├─ FR002 (its changelog)     editorial)      every changed sentence
         └─ WO001, WO002, …                         cites BRnnn-FRnnn-CLnnn ──┐
                                                                             │
              ◀──────────────────── grep-able provenance ────────────────────┘
```

- The **event axis** is event-sourced: documents are born, accumulate CL rows
  while alive, and become **immutable** when their BR commits. Nothing is ever
  rewritten; corrections are new rows that supersede old ones.
- The **state axis** holds **projections** (read models): documents edited in place so
  they always describe the present. They are *derived* — authority over *why* they say
  what they say lives in the event axis, reachable through citations.
- The **fold** is the act of updating a projection to absorb an event-axis change. In
  git the fold is automatic (`checkout` materializes all history); here it is
  **editorial labor** — a human or agent rewrites prose. That difference is why commit
  gates must verify the fold happened (see [`execution.md`](execution.md)).

Why two axes instead of one: a single in-place doc loses *why* (audit fails); a single
event log makes *now* a replay computation (reading fails — and for agents, replay is
token-prohibitive; this model rejected git archaeology as the history mechanism for
exactly that reason). Two axes + citations give O(1) reads of the present and O(1
grep) reads of the past.

> **Sidebar — convergent evolution.** Regulated manufacturing (FDA 21 CFR 820 / ISO
> 13485) arrived at the same split under audit pressure: the *Design History File*
> (append-only design decisions) vs the *Device Master Record* (current authoritative
> spec) vs *Device History Records* (per-unit build evidence) map one-to-one onto our
> event axis, permanent projections, and WO/orbit evidence. We do **not** import those
> terms — the correspondence just tells us the design isn't arbitrary.

## The species

A species earns existence only by answering a question no other species answers:

| Species | Axis | Question it alone answers | Mutability |
|---|---|---|---|
| **BR** | event | *Why are we doing this? What did we commit to?* | amendable while HEAD, then immutable |
| **FR** | event | *What exactly must the feature do (as a delta)?* | frozen when its BR commits |
| **CL** | event | *What changed, when, under whose authority?* | append-only rows |
| **S** | state | *How do we know the promises still hold?* | living suite, stable IDs |
| **WO** | event | *Who carried the change, in what work?* | process record |
| **permanent** | state | *What is true right now?* | edited in place, always cites |

## BR — Business Requirement

A **charter** born from a leadership decision: purpose, definition, necessity, and an
outline of the features it commits to. The unit of initiative — what an epic is in
ticket systems, except it is a *document with a lifecycle*, not a container that
vanishes on completion.

**The commit model.** The lineage unit is a **project** — an independent unit with its
own single `docs/` folder. (A repo may hold several projects, each with its own `docs/`;
a **subproject** — e.g. a frontend or backend package — is *not* independent and has **no
BR lineage of its own**.) A project keeps a **single, linear main lineage of BRs**; each
finished BR is **one commit** on that lineage — one project ↔ one series (1:1). There is
no branching and no merge machinery — at most **one BR is active per project** at a time
(BRs run **sequentially**), and the active BR is the in-flight commit being prepared:

```text
  project lineage: [BR001]──[BR002]──[BR003]──▶ BR004 (active: changelogs open,
                    committed, immutable        projections tracking live)

  states:   planning ──▶ active ──▶ committed
            (charter     (FRs        (sealed: one more commit
             + FRs        executing    on the lineage; changelogs
             authored)    via WOs)     stop accumulating — forever)
```

- **"Commit" is a metaphor, not a git op.** Committing a BR is a *documentation* state
  change — seal it, close its changelogs, move its file; git is untouched and every WO's real
  commits stay in history. The BR lineage is the *requirement* lineage laid over git, not
  the git DAG.
- **States**: `planning → active → committed`. Gerund forms are deliberate: they cover
  the state from its beginning ("planned" would imply a prior state that doesn't exist).
- **No abort.** Under continuous projection, an active BR's progress has already merged
  into reality (code shipped, projections updated); it cannot be unwound. A failed
  initiative **early-stops**: commit with reduced scope, record the dropped FRs in the
  changelog, let a future BR pick up the remainder. Killing product behavior later is a
  *new* BR that edits the projections — a new event, not a state change on an old one.
- **Amend** is permitted only on the **HEAD** (most recent committed) BR, only in the
  **gap** when no BR is active, and only for issue/bugfix-grade corrections. An amend
  may add or clarify, but **may not change the meaning of any CL row that is
  already cited** — substantive change requires a new superseding row (and possibly a
  new BR). This inherits git's amend safety rule with one twist: our BR IDs don't
  change on amend (no broken references, unlike rewritten hashes), so the danger is
  *silent meaning drift* under a stable ID — hence the cited-row rule.

## FR — Feature Requirement

A concrete feature spec **owned by a BR** (containment: the ID path is `BRnnn-FRnnn`,
where the FR segment is a **number** like BR and CL — never a rename-prone slug; the
feature's descriptive name is a title, `FR002: <title>`, not part of the path; the FR
file is `feature-requirements/002-<slug>.md` in the bundle). Authored during the
BR's planning stage from two inputs: the BR
charter, and the **designer's UI specs (HTML)** — which are *inputs, never sources of
truth* (when a projection and a design artifact diverge, the projection wins; the
design is a snapshot of intent, not a contract).

Two disciplines:

- **Delta or new — never restated.** An FR for an existing capability describes what
  *changes* relative to the current permanent docs — a delta, citing the sentences it
  will change. An FR for a brand-new capability is a **new spec** — its base is
  empty, so the delta is the whole feature. What is forbidden in both cases is
  **restating unchanged truth**: restating creates a second copy that drifts. (The
  analogy: FRs are migration files; permanent docs are the schema snapshot; a
  migration may alter or create, and either way the snapshot stays the single fold.)
- **No own lifecycle.** FRs delegate their lifecycle to the owning BR: "all FRs
  settled" is the core of the BR's commit condition. An FR carries its own changelog
  and proposes **S-deltas** (below), but it is never individually "committed."

## CL — the changelog

CL is **not a document species — it is a changelog pattern** that every living
event-axis document instantiates: the BR has one, each FR has one. A **freshly minted BR
or FR is born with an empty changelog** — no rows yet is the natural initial state, and
rows accrue only as changes land, so a young or never-amended BR/FR legitimately carries
none. A row records one delta:

```text
| id    | date       | delta (what changed, from → to)        | rationale (why)      |
|-------|------------|----------------------------------------|----------------------|
| CL012 | 2026-07-05 | login gate: popup → modal-with-replay  | popup broke home     |
|       |            | (supersedes CL009)                      | flow; owner review   |
```

Changelog law:

- **Rows never move.** A change that touches two levels (say, an FR-level edit that
  turns out to change BR-level intent) produces **two rows** — one in each changelog —
  and **causality sets the citation direction**: the row recording the cause is cited
  by the row recording the effect. Nothing is ever relocated "up" or "down."
- **Rows are cited by full path**: `BR003-FR002-CL012`, or `BR003-CL002` for BR-level
  rows. Local numbering + path = globally unique, prefix-greppable
  (`BR003-` = the whole initiative, `BR003-FR002-` = one feature's history), and the
  ID itself tells you where the row lives.
- **Changelogs close at commit — into immutable anchors.** A committed BR's changelogs
  never grow again; their rows become the stable citation targets. Because BRs are sequential,
  a *later* BR always cites **already-frozen** rows (live-row citation happens only within
  the active BR, and as permanent flux markers). Post-commit corrections follow the amend
  rules (BR section) or become a new BR.
- Keep rows **cheap to write**. The moment recording a small decision feels like
  ceremony, decisions start leaking into silent edits — an audit trail is only as good
  as its lowest-friction path.

## S — scenario tests

Executable acceptance scenarios — the **product-side** acceptance/regression layer
(recommended, not mandatory; see § Feature docs). The **living suite is a state-axis
projection** —
**one file per scenario** (`scenario-tests/Snnn-<slug>.md`), 1:1-mirrored by a runtime
spec (`Snnn-<slug>.spec.ts`) — while FRs only **propose S-deltas** ("add S060, modify
S012, tombstone S017") that land in the projection as part of the fold.

Numbering law:

- **Flat stable IDs** (`Snnn`), never renumbered, **encoding nothing** — classification
  lives in each file's header, not in the ID.
- **Removal = tombstone** — the file stays, marked removed, citing the CL row that
  killed it. A skipped number is recorded as *void* so it isn't mistaken for a tombstone.
- Sub-numbering (`Snnn.1..4`) for the same invariant asserted per page/surface, so a
  break reds exactly where it broke.
- **Header carries the machine-checkable metadata**: the feature docs it covers
  (M:N links — see the ownership rule below), its **fidelity floor**
  ([`orbit-engineering.md`](orbit-engineering.md#autonomy--the-orbit-gradient)), and its
  memory-batch group. The index + traceability + coverage/floor debt are **autogenerated
  and `--check`-verified** by a sync tool (a project-local script) — a hand-maintained
  matrix is not the SoT; the per-file headers are.

Coverage is the **orphan-doc rule** (bidirectional enforcement, `orbit-engineering.md`):
every leaf feature doc must be linked by ≥1 scenario, and every runtime spec must map to
a scenario file. Frontend agents implement scenarios (e.g. Playwright) with test titles
carrying the `Snnn` id; the orbit loop re-runs the same specs at every fidelity level ≥
the scenario's floor.

## WO — Work Order

The **unit of work** the initiative issues to the production line — the "cars" that run on
the BR "highway" (see [`README.md`](README.md)). A WO maps to **0, 1, or many PRs** (a
doc-only WO may open none; a large one may span several) — it is *not* defined as
"PR-sized". A WO is a **process record** — plan, checklist, execution context, links — and
never a source of truth for requirements.

- **Every WO parents to a BR** — normally the active one, carrying its FRs into code. A WO
  never floats free.
- **The spec-conformant bugfix** is the one WO that carries **no CL row**. Discriminator:
  **"does this change require editing a permanent sentence?"** — if yes, it is intent
  change → BR/FR/CL path (however small; micro-BRs are legal); if no (the docs already
  state the correct behavior; code merely drifted from it), the WO carries the fix with no
  CL row — documented truth didn't change. It still parents to a BR: the active one,
  or — in the gap between BRs — the **latest** one (resume + amend). Commit freezes the
  **guardrails** (FR/S/CL), not the WO traffic list, so a committed BR can still take a
  maintenance-WO backref while its changelogs stay closed.
- Result vs process: **CL rows record outcomes** (the delta that landed in truth);
  **WO logs record the journey** (attempts, findings, dead ends). Same event, two
  records, no double-entry: cite, don't copy.

## Permanent docs — projections

The state axis. Formally: **read models of the event stream**, maintained by
**continuous editorial folding**.

- **Continuous**: projections track the *active* BR in real time — there is no
  "reflect everything at commit" batch. The commit gate only *verifies* the fold is
  complete. A sentence citing an active BR's path is thereby a **flux marker**: grep
  for citations of active BRs and you have the exact set of currently-unstable claims
  (a "stable view" is computable by excluding them). The fold's atomic unit is the
  **truth-changing merge**: a change that alters truth lands its projection edit in the
  *same* motion, while a WO that changes no truth (a spec-conformant bugfix) folds nothing.
- **Editorial and lossy — in one dimension only.** Loss must be split into two
  dimensions, because they behave oppositely:
  - **Temporal loss — universal, and a feature.** Projections drop history (the
    trial-and-error, the superseded attempts). That is what makes them cheap to read
    — for agents, the difference between O(doc) and O(history) token costs. History
    stays one grep away through citations.
  - **State loss — governed per document by a coverage contract** (next section).
    Some projections compress on purpose; some must be complete.
- The projection layer is the **onboarding surface**: a newcomer (human or agent)
  reads permanent docs first and knows the present; only disagreements or curiosity
  require following citations into the event axis.

### Feature docs vs mechanism docs vs FR/CL — one fact, one layer

A product capability is projected onto three layers, each answering a different
question. **A fact lives at exactly one altitude; the others cite it, never restate it.**

> **Recommended, not mandatory — the product side.** The product-side recommendation is
> just three things: the **`features/`** layer (the promises), the **`scenario-tests/`**
> that cover them, and **orbit engineering** — the pipeline *promises → scenarios → runtime
> → orbit gate* that guards a shipped product's reliability. Recommended, not required;
> folder names and `permanent/`'s subfolder taxonomy stay project-chosen (the table labels
> below are only examples). The **HOW/mechanism layer is not part of this recommendation** —
> documenting how the system is built is universal, whatever a project names it.

| Layer | Path | Axis | Answers | Coverage |
|---|---|---|---|---|
| **Feature (WHAT)** | e.g. `permanent/features/<feature>/*.md` | state | **WHAT the product must do** — the user-observable promise | **Total** — the SoT for coverage; **one testable promise per doc** (split when two promises could rot independently); every leaf linked by ≥1 scenario |
| **Mechanism (HOW)** | e.g. `permanent/architecture/*.md` | state | **HOW it's built** — token/session model, tables, transport, delivery/tier ACL, storage | Total over its mechanism slice; referenced *by* the WHAT docs, never duplicated into them |
| **FR / CL** | `docs/<nnn>-<slug>/feature-requirements/*` + changelogs | event | **What CHANGED, when, whose authority** — the delta + provenance | Delta-only; both state layers cite it inline |

- **Feature docs are small and per-promise.** The folder is the grouping — **group-ID
  handles are killed** (no more `AU-1`-style handles); the address is the document
  path, and scenarios link those paths (M:N). One `##`-per-group monolith is an
  anti-pattern: it forces cross-cutting edits and hides per-promise coverage gaps.
- **The failure mode this prevents is projecting one promise onto two state-axis docs**
  (a mini-monolith one level down). Worked example — **authentication quadruple-stated**:
  the event-axis delta (a frozen FR), `architecture/authentication.md` (HOW), and a prose
  summary in a requirements monolith re-copying the FR. Fix: the **promise** (account
  model, gating, replay, expiry) lives in `features/authentication/*`; the **mechanism**
  (JWT / refresh / rotation) lives only in `architecture/authentication.md`; the
  **delta** stays in the FR and its CL rows. The prose summary carried no fact the other
  three didn't — it is **deleted**.
- If you can't say which of the three layers a sentence belongs to, it is **framing** →
  push it up to `product/`.

## Citations & the two dependency graphs

The word "depends" means two different things here; keep them separate:

```text
  CONTAINMENT (a tree)                    CAUSALITY (a graph)
  who owns whom — encoded in ID paths     what caused what — encoded in citations

  BR003                                    BR003-CL002 ◀──── BR003-FR001-CL012
   ├─ FR001                                ("FR-level row cites the BR-level
   │   └─ CL-1..k                            row that caused it — or vice
   ├─ FR002                                  versa; direction = causality,
   └─ WO001, WO002                         regardless of hierarchy")
```

- **Containment** gives namespaces and lifecycle delegation. It never crosses BRs.
- **Causality** is drawn by citation between CL rows and from permanent sentences
  to CL rows. It crosses hierarchy freely and in both directions.

The citation invariant (the load-bearing one): **every changed sentence in a permanent
doc carries an inline citation of the CL row that changed it** — `(BR003-FR002-CL012)`.
Permanent docs therefore need **no changelog table of their own**: their history *is*
the set of citations, and git remains a backstop, not the mechanism. (What's forbidden is
a changelog *of the document itself*; a list that **is** current truth — e.g. "currently
deprecated endpoints" — is legitimate state, not history.)

A citation of a *frozen* (committed) row runs in one of two modes — the model's core
symmetry:

- **load-bearing** — the old decision still holds, and the new work cites it as the
  foundation it stands on.
- **supersede** — the old decision no longer holds; a **new BR** adds a superseding
  CL row that cites the old one (causality points new → old). This is exactly the
  "no-abort / kill-behavior = new BR" rule: history is never rewritten, only superseded.

## Coverage contracts — why totality is load-bearing

Every projection declares its **coverage contract** — its completeness obligation over
current truth:

| Contract | Meaning | Examples |
|---|---|---|
| **Abstracting** | deliberately compressed; core only | strategy, product-concept |
| **Total** | every current fact in its declared slice must be present | feature-spec docs, the scenario doc |

The two contracts sit on a **slope**, not a coin-flip. Across the species
`BR → FR → permanent spec → S`, the completeness obligation rises from
**essential / foundational / abstract** (a BR charter compresses to intent) to
**total / complete / exhaustive** (the scenario doc must enumerate every promise). It is
the same axis as the guardrails in [`README.md`](README.md) — FR = *what*, S = *how well*.
So the partition below isn't arbitrary; a project only chooses *where on the slope* to draw
its abstract/total line.

Totality is not a quality preference — it is the **soundness condition of the orbit
gate**, via this chain:

```text
  feature specs (total over product promises)
      │   traceability: every requirement → ≥1 scenario      (coverage direction)
      ▼
  scenario doc (total over the specs)
      │   adoption: every runtime spec → a scenario row       (reverse direction —
      ▼             orphan specs rot; they get no re-run protection)
  runtime suite
      │   write-once, re-run unchanged at every orbit
      ▼
  promotion gate: "all green" ⇒ "nothing promised is broken"   ← only true if the
                                                                  chain above holds
```

Break any link and green becomes a false signal — the one thing an autonomous loop
cannot survive. Two enforcement mechanisms are therefore rules, not suggestions: the
**orphan-doc rule** over the scenario headers (forward) and the **orphan-spec rule**
(backward; see [`orbit-engineering.md`](orbit-engineering.md#bidirectional-enforcement)).

Two honest limits:

- **Product↔spec totality is not greppable.** A missing fact has no search term. It is
  guaranteed only *procedurally* — every change flows through the event axis, and the
  commit gate checks the fold. This is why the invariants below carry real weight.
- **How totality is partitioned across documents is a per-project choice.** One
  project may hold specs abstract and push exhaustive edge cases into the scenario
  doc; another may make one total spec doc. The mechanism Factory OS fixes is only:
  *declare the contract and the slice in each doc's header, and make the slices
  jointly total.*

## Invariants

1. Every permanent-doc change cites its CL row inline (`BRnnn-FRnnn-CLnnn` or
   `BRnnn-CLnnn`). Permanent docs have no changelog table of their own (a list that *is*
   current truth is state, not a changelog).
2. CL rows never move; a two-level change = two rows; causality sets citation
   direction.
3. Containment (ID paths, a tree) and causality (citations, a graph) are distinct
   dependency relations — never encode one in the other.
4. Projection is continuous: permanent tracks the active BR in real time; commit
   verifies the fold, it doesn't perform it. Citations of active BRs = flux markers.
5. BR commit gate: all FRs settled **+** permanent reflected & cited **+** scenario
   suite green *(where the project keeps one)* **+** the charter's success criteria checked.
6. Amend: HEAD BR only · gap only (no active BR) · may not change the meaning of an
   already-cited row (that takes a new superseding row).
7. Spec-conformant bugfixes carry no CL row (documented truth unchanged) but still
   parent to a BR — the active one, or the latest in the gap. The discriminator: *does
   this change a permanent sentence?*
8. At most one active BR **per project** (BRs are sequential); the BR lineage per project
   is single and linear. Subprojects have no lineage of their own.

## Folder semantics

The event axis is **not**
a single folder: the active BR is a numbered **bundle at the docs root** (there is only
ever one — the folder's uniqueness *is* invariant 8), and committed BRs move whole into
`committed/`:

| Collection | Holds | Note |
|---|---|---|
| `docs/<nnn>-<slug>/` *(≤1 at a time)* | THE active BR bundle: `business-requirement.md` (charter + work tree + CL) · `feature-requirements/<nnn>-<title>.md` · `work-orders/<nnn>-<title>.md` (open at root, finished in `done/`) | No `active/` wrapper. Gap state = no numbered folder at docs root = amend window open |
| `docs/committed/` | The BR lineage: one immutable bundle per committed BR (`git mv` target at commit) | Starts empty (`.gitkeep`); no README of its own — lineage summaries live in `docs/README.md` |
| `docs/README.md` | The thin map: current BR pointer, folder tour, ID/minting rules, BR lineage + BR-level tombstones | The *operational* dashboard (WO DAG, statuses, WO tombstones) lives in the active charter's work tree |
| `docs/permanent/` | State axis: all projections | Each doc's header declares its coverage contract (abstracting / total / reference) and slice |
| `docs/export/` | Human-facing derived views | Derived from permanent only; regenerate, never patch facts in an export |
| `docs/fleeting/` | Session notes, drafts awaiting promotion | Promote or expire; WO logs absorb most session findings |
| `docs/raw/` | Verbatim external inputs | Never edited; designer UI-spec snapshots land in `raw/design/`, external API specs in `raw/api-specs/` |
| `docs/deprecated/` | Retired process **law** (not records — records live on as WOs) | Banner-marked, kept for citation resolution only |

- **Entrypoints**: every folder that needs explaining has a `README.md`, governed by
  the reading-spine law (next section; the former "root README carries the full
  entrypoint DAG" clause is superseded).
- **Deletion**: `git rm` + a tombstone row in the relevant dashboard/registry. **No
  `deleted/` folders** — git history is the archive. The tombstone is a **pointer, not the
  record**: the killing decision lands as a CL row in the owning changelog, and the
  tombstone cites it. Freed numbers stay **burned** — never recycled (full protocol:
  [`execution.md` § Revoking a WO](execution.md#revoking-a-wo)).
- **Cohesion — one `docs/` per project.** Everything above lives in the single
  project-root `docs/`: the event axis and every projection. There are **no
  subproject-local `docs/` folders**; a projection specific to a subproject is namespaced
  *inside* the tree (e.g. `docs/permanent/frontend/`). Cohesion is at **project** scope,
  so a cold reader has exactly one tree to read.

## Entrypoints — READMEs & the reading spine

*(This law supersedes the earlier "root README carries the full entrypoint DAG" clause
and absorbs the retired readme-guidelines. Motivation: as a project grows, READMEs
multiply across hierarchy levels and degrade; a human can no longer tell what to read
first or in what order. The hub-shaped root README — every role, one file, a
hand-drawn global map — is the rot source this law removes. A navigator/runbook
species taxonomy was considered and dropped as overcomplicated; content rules attach
to **three specific files only**.)*

Every `README.md` is an **entry point, not a container**: it exists to get a reader
into its folder. A README that bloats past that job is failing it — extract the
content into a dedicated doc (product truth → `docs/permanent/`; component detail →
a child README) and keep a link.

**The spine.** The understanding path is a linked list:

```text
README.md ──▶ docs/README.md ──▶ docs/permanent/README.md ──▶ (fan-out via the map)
```

Each spine node carries exactly **one onward link** — "one link" caps the
*next-station pointer*, never the file's total links (depth-1 maps and inline
references link freely).

**The three legislated READMEs.** Only the spine's three files carry
content rules, and the rules are **include-lists** — what must be present, never
section order or shape:

| README | must include |
|---|---|
| root `README.md` | overview (free length) · metadata (dates · team · owner · status · license pointer) · depth-1 folder map (one line + link per top-level folder; links point at **directory paths** — the platform renders the README) · the onward link → `docs/` |
| `docs/README.md` | the current-BR pointer (the active charter = the operational dashboard) · depth-1 map of `docs/` · BR lineage + BR-level tombstones · compact ID/minting rules · the onward link → `permanent/` |
| `docs/permanent/README.md` | the three views, coarse to complete — ① depth-1 index table ② reading order ③ README DAG (detailed below) |

**Every other README is free-form** — it explains its folder however the folder
needs; no species, no template. The root additionally keeps **no duplicated SoT**:
work status lives in the active charter's work tree, product truth in `permanent/`.

**Recursion boundary.** Depth-1 recursive navigation — each README lists only its
own children — covers the **root and the `docs/` tree only**. `permanent/` is exempt:
it grows with every BR, and forcing readers to hop folder-by-folder through it is
cognitive overhead, so it gets one curated map instead.

**The permanent map.** `docs/permanent/README.md` is the single curated global map of
the projection layer — **three views, coarse to complete**:

1. **Index** — a depth-1 table: one row per subfolder, one-line description, link =
   directory path. The overview.
2. **Reading order** — a numbered path, **cross-level allowed** (it may point deep),
   each step stating *what you learn there*. One step further.
3. **README DAG** — the comprehensive map of README-bearing directories. Notation:
   **nodes = directory names** (one word — only directories that have a `README.md`
   are nodes; the DAG's structure expresses the paths), drawn as an ASCII tree with
   `─▶` cross-edges. No links inside the code block — views 1–2 carry the links.

**Completeness stays mechanical**: `find . -name README.md` (with the project's
exclusion list) — every hit must be (a) on the spine, (b) in some README's depth-1
map, (c) on the permanent map, or (d) a component-internal / vendored-upstream file
reachable from its component's README. No sync script until the check demonstrably
fails by hand.

## Worked example: one feature, end to end

A synthetic walk-through — an unnamed web app adds a password-reset feature — to
*feel* every species and duty once:

- **BR.** Leadership decides account recovery is blocking adoption. `BR007` is minted:
  purpose (cut support load), definition (self-serve reset, email-verified), success
  criteria ("a locked-out user regains access unassisted; suite green at orbit-1").
  State: `planning`.
- **FR.** `BR007-FR001` is authored as a **delta** against
  `permanent/features/authentication/`: it cites the exact sentences it will change
  (session invalidation on reset) and proposes its **S-deltas**: add `S041` (reset
  happy path, floor 0), add `S042` (token expiry + reuse rejection — needs a real
  backend, floor 1), modify `S017` (login error copy).
- **CL.** Mid-build the owner swaps the token channel from a 6-digit code to a signed
  link. One row — `BR007-FR001-CL003 · code → signed link · email clients mangle
  codes` — and the permanent edit lands **in the same motion**, the changed sentence
  citing `(BR007-FR001-CL003)`.
- **S.** `scenario-tests/S042-reset-token-expiry.md` is created with its header
  metadata (covers `features/authentication/password-reset.md`, floor = orbit-1); the
  runtime spec `S042-*.spec.ts` carries the ID in its title. The orphan-doc check now
  passes for the new leaf doc.
- **WO.** `BR007-WO004` carries the backend work in its own worktree
  (`wo/004-reset-token`): checklist kept live, dead ends in the execution log,
  outcomes cited to the CL rows — then it lands **three ways** (CL row · permanent
  edit · S-delta) in one merge.
- **Commit.** All FRs settled, fold verified by grep, suite green at orbit-1, success
  criteria checked → `git mv` the bundle into `committed/`; the changelogs freeze into
  citation anchors. A future BR that kills email reset entirely will **cite** — never
  rewrite — these rows.

See also: [`execution.md`](execution.md) for the operations on this model,
[`orbit-engineering.md`](orbit-engineering.md) for the verification loop.
