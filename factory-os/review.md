# Adversarial blind review

> Last updated: 2026-12-01

## TL;DR

Use adversarial blind review (ABR) to check a change against its requirements.
The reviewer starts with fresh context and records findings, hygiene results,
and a verdict for each round. Use this guide to set review scope, run the
rounds, or write the review record. The [work-order lifecycle](execution.md)
sets the approval points. [Landing](landing.md) covers preparation and final
hygiene after review approval.

## Table of Contents

- [Adversarial blind review](#adversarial-blind-review)
- [Reviewer scope](#what-the-reviewer-sees--and-never-sees)
- [Work-order artifact exception](#the-blind-is-the-floor-scope-is-per-change)
- [Conduct and hygiene](#conduct)
- [Review record](#the-report)
- [Rounds and escalation](#the-review-loop-and-the-escalation-exception)
- [Review templates](#review-templates)

## Adversarial blind review

Every change is reviewed **before landing** by a reviewer that is **blind to the
implementation story and adversarial toward its result**: it judges the artifact
against the requirements, never against the implementer's narrative, and it starts
from the assumption that defects exist and is tasked with finding them.

### Roles

| role | who | duty |
|------|-----|------|
| implementer | the agent assigned the WO | implement · run its reviewer · fix findings · prepare landing |
| reviewer | an isolated agent, fresh context | find defects · hygiene sweep · verdict |
| owner | the human | [approve mint, implementation, push, and merge](execution.md#owner-approvals) · decide escalated matters |

**Agent hierarchy.** A plant may run its agents as a tree: an agent that spawns another is its
**parent**, the spawned one its **child**. A parent manages its children's lifecycle and passes only
the best result up; it may let children explore broadly and collate them, and may spawn several
independent critics. Escalation follows the tree up to the owner. The reviewer is the one child
that inherits nothing: it starts with a fresh context, whoever its parent is
([`orchestrator.md`](orchestrator.md)).

### What the reviewer sees — and never sees

Start from the [separate reviewer brief](orchestrator.md#briefs). It names the
review scope and points directly to the evidence the reviewer may open.

**The standard set:**

1. **The diff**, with work-order paths mechanically excluded by default:
   `git diff <base> -- . ':(exclude)docs/**/work-orders/**'`.
   - For the tracked diff the pathspec is the guarantee — blindness by
     construction, not by discipline.
   - `git diff` never shows **untracked** files: list them with
     `git status --porcelain` and read each directly, skipping work-order paths —
     for untracked files the skip *is* discipline, the one spot construction
     cannot cover.
   - **A named commit, the working tree checked too.** The implementer commits before each
     round, on a clean tree, so the diff is the base up to that commit and the verdict names
     the commit it reviewed. The reviewer still runs `git status --porcelain` at the start and
     the end of its round, just in case: any staged, unstaged or untracked change is read like
     the diff and reported as a finding, since it is not in the named commit. Fixes between rounds are appended as new
     commits, never amended, so every round's named commit stays as it was read.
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
4. **Review history** — the bundle's `reviews/` folder and finished bundles'
   (`docs/done/*/reviews/`): how this project reviews — the patterns, the
   strictness, the security emphases, the owner's accumulated review sense.

**What it never sees:**

- Work-order content, except for the named document diff in a
  [work-order artifact review](#the-blind-is-the-floor-scope-is-per-change).
- The implementer's session and any implementation briefs, handoffs, or
  delegation notes that expose the same approach, decisions, or reasoning.
- The blind is **content-level, not existence-level**: WO IDs legitimately appear
  in charters and dashboards; what stays dark is the implementation narrative.
  The blind applies to all information the reviewer receives.

### The blind is the floor; scope is per change

- **The floor.** Always exclude the implementer's session. Use
  the work-order path exclusion in the normal implementation review, including
  when it moves the work order to `done/`.
- **Work-order artifact review.** When creating or revising a work-order
  document is itself the deliverable, the recorded ABR scope names that artifact
  and the exception. Review only its changed text, using
  `git diff --unified=0 <base> <review-commit> -- <named-path>` separately from the normal
  filtered diff. Keep other work-order paths excluded. Record this as an
  explicit exception on `Blinded:` and name the diff on `Read:`. Use a fresh
  reviewer for subsequent implementation reviews in that BR.
- **Everything else about the reviewer's context is the implementer's judgment**,
  composed per change so the review is fair — an artifact that *states* its own
  conclusions may need the raw evidence read first; a documentation change may put
  files in `docs/permanent/` that are the artifact under review rather than the
  reference layer to trust. Composing that context is part of running the review
  well.
- **Set the review scope before starting the reviewer.** The implementer
  records the blind on the `Blinded:` line. The orchestrator asks the owner
  about any scope decision that needs the owner's judgment.

### The round header: `Blinded:` and `Read:`

The round header records the scope in two lines, written by different parties, in
the order they happen:

- **`Blinded:` comes first** — the blind is set before anything is
  read. It is the **implementer's** declaration, written as paths or globs
  (`docs/**/work-orders/**`), plus anything further held back.
- **`Read:` is the reviewer's own** enumeration of what it actually opened — plain
  file paths are fine; a glob is optional compression for when it says the same
  thing more clearly and concisely (`docs/permanent/br002-*.md` rather than
  sixteen filenames).
- **Path form on both lines makes the check mechanical**: a read that matches a
  blinded path breaks the blind unless it is the named diff allowed by the
  recorded scope.
- **Both lines describe the reviewer**, which is what makes a contradiction
  between them legible at a glance rather than needing translation.
- **Neither party writes the other's line** — that is the point: a `Read:` that
  contradicts `Blinded:` shows a breach with nobody policing one, and a source
  nobody thought to hand over is legible as an absence rather than invisible.
- The review file is **append-only and stays with its BR's bundle**, so a later reader can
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
  reviewer reads its own history without ever touching the excluded path.
- Review files and work orders do not cross-cite each other. A review's
  `<change-slug>` is descriptive and does not use a WO ID or slug. The only
  exception is naming the artifact path in the scope and findings of a
  [work-order artifact review](#the-blind-is-the-floor-scope-is-per-change).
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
  (`.DS_Store`, scratch files, logs) ④ agent attribution that exposes session
  URLs in commit messages or PR text. An *approve* requires a clean sweep; a hit is
  an ordinary finding, handled inside the loop. These are the first **N of
  N + 1 passes** — the lander re-runs the sweep once more at [landing](landing.md#the-landing-protocol).
- **The size rule for ②** — measured per added or changed file:
  - **1 MiB or more:** the sweep lists it with its size and reason, and the owner decides
    case by case: let it go over, shrink or squeeze it under 1 MiB, split it, or another
    way. It lands only with the **owner's explicit confirmation**.
  - **50 MiB or more:** it **never lands**.

### The report

Lives in the owning bundle at `reviews/<YYMMDD-HHMM>-review-<change-slug>.md`:

- **Date-prefixed** (`YYMMDD-HHMM`) — the one deliberate exception to `nnn-`
  numbering, because chronology is how review history is read.
- **One file per review loop; one row per finding** — severity · `file:line` ·
  the requirement implicated · the concrete failure scenario — closed by a round
  verdict: **approve** or **request-changes**.
- **Append-only** — each round appends a section; earlier rounds are never edited,
  so the history stays transparent.
- **Never deleted** — it stays with its BR's bundle.
- Findings that expose requirement gaps **promote to CL rows** citing the review.

### The review loop and the escalation exception

```text
  ABR begins (scope recorded)
        │
        ▼
    round N: review + hygiene sweep ──▶ verdict
        ▲                                 │
        │                        ┌────────┴─────────────┐
        │                 request-changes        approve (clean sweep)
        │                        │                      │
        │                implementer fixes              ▼
        │                        │                     landing
        └── same reviewer ◀──────┘
            re-reviews the new diff (round N+1)

    exception: a finding that is the OWNER's decision ─▶ HOLD the loop
               ─▶ Ⓗ owner re-affirms / re-decides ─▶ resume
```

- On **request-changes** the implementer fixes and the **same reviewer** re-reviews
  the new diff, appending round N to the same file — its context holds only its
  reviews, so blindness survives the rounds.
- The review loop runs to **approve** and then landing preparation begins.
  A finding that needs the owner's decision pauses the affected work.

**The escalation exception — a finding that belongs to the owner holds the loop.**

- The loop's autonomy covers defects in the **implementer's artifacts** — that is
  what "the implementer fixes" means.
- A finding that instead **falsifies the premises of a recorded owner ruling** —
  or whose repair would re-ground an owner decision, change an accepted risk's
  factual base, or otherwise make a choice only the owner can make — is **not
  foldable**: repairing it in place leaves the record claiming the owner decided
  on facts the owner never saw, and an accepted risk re-grounded without the owner
  is indistinguishable from an edit nobody approved.
- **The protocol**: the implementer **holds the loop** → the orchestrator briefs
  the owner with the corrected facts and asks for a decision → the loop
  resumes after the owner's word → the fold row records the escalation with
  the ruling quoted.
- **The trigger is ownership of the decision, not severity**: a decision-class
  finding (in practice usually a major) holds the loop; every other finding —
  including majors that leave all owner decisions intact, and all minors and
  nits — folds autonomously and reaches the owner as the review trail after the
  verdict.

## Review templates

**Reviewer kickoff prompt** (spawn an isolated agent — it must carry none of the
implementer's context):

```text
Perform an adversarial blind review (ABR) of the implementation. Assume defects
exist.

Your standard set — the Scope line below may narrow or widen it:
1. this diff at the named review commit (work-order paths excluded):
   git diff <base> <review-commit> -- . ':(exclude)docs/**/work-orders/**'
   plus untracked files — git diff never shows them: list them with
   git status --porcelain and read each directly (skip work-orders/ paths).
   In a multi-repo change run BOTH commands in EACH repo: a superproject diff
   shows a submodule only as a pointer bump.
2. related source code in the repository
3. the requirements layer: the BR charter, its FRs, and the permanent
   projections THIS CHANGE DOES NOT TOUCH. A projection the change writes or
   edits is artifact under review, not reference to trust — the diff decides,
   not the folder.
4. review history: the bundle's reviews/ and docs/done/*/reviews/
Keep work-order files closed. If the recorded scope names a work-order document
as the deliverable, read only its separate zero-context diff and keep everything
else on those paths blind. You have no access to the implementer's session.

Use any built-in review, security analysis, or repository analysis capabilities
available in your environment.

Focus on: correctness, requirement compliance, bugs, edge cases, performance,
security, maintainability.

Cheap falsification is allowed (unit tests, lint, type checks, imports, small
scripts); expensive reruns are not.

Each round, also run the hygiene sweep: secrets/credentials, large files,
unintended files (e.g. .DS_Store), agent-attribution leakage. An approve requires a
clean sweep. Large files: list every added or changed file of 1 MiB or more with its
size and reason (it lands only with the owner's explicit confirmation); a file of
50 MiB or more is a blocker. Agent-attribution leakage is its own class because the
agent writes it itself and will not find it by searching for other people's secrets:
an assistant session URL in a commit trailer or PR body is a private endpoint with an
opaque identifier, and it reaches the remote in the same motion as the change.

Scope for this review: <the blinded globs and sources, including
`docs/**/work-orders/**` and `implementer-session` — any named artifact
diff exception, what to read first, and which documents are under review>.
Put the globs and any exception on the round header's Blinded: line.
On Read:, list what you actually opened by path or glob.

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
Blinded: docs/**/work-orders/** · implementer-session [+ <further sources or globs>] [except diff: <named artifact path>]
Read: <paths or globs you actually opened, e.g. docs/permanent/br002-*.md · src/**>
| # | severity | where | requirement | failure scenario |
|---|----------|-------|-------------|------------------|
| 1 | blocker / major / minor | file:line | BRnnn-FRnnn | what breaks, concretely |

Hygiene sweep: [ ] secrets/credentials · [ ] large files (≥ 1 MiB listed for the owner · none ≥ 50 MiB) · [ ] unintended files · [ ] agent attribution
```
