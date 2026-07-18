# Orbit Engineering — the verification loop

> Last updated: 2026-07-18

## TL;DR

A loop-engineering methodology for autonomous agent workflows: **author each scenario
once, then re-verify it unchanged in progressively more realistic environments**
(orbits), promoting only by discrete, fully-green **quantum jumps**. Its load-bearing
addition is the **soundness condition** — a gate means anything only if the suite is a
*total projection* of the requirements — plus the enforcement rules that keep it total.

> **Recommended, not mandatory — the product side.** Orbit engineering and its scenario
> suite are the acceptance/regression machinery for a repo that ships and operates a
> **product**; a project without that need may run without them. (See
> [`documentation.md`](documentation.md) § Feature docs.)

**Use this when:**
- defining the done-gate of a WO, PR, or BR commit
- authoring or reviewing scenario specs (what may they assume? what must they expose?)
- a suite got slow, flaky, or green-but-wrong — the failure taxonomy is here

**Don't use this for:**
- where scenarios *live* and their numbering law → [`documentation.md`](documentation.md#s--scenario-tests)
- BR/WO lifecycle mechanics → [`execution.md`](execution.md)

## Table of Contents

| Phase | Section |
|-------|---------|
| 1. Model | [Mental model: atomic orbits](#mental-model-atomic-orbits) · [Quantum jump = promotion gate](#quantum-jump--promotion-gate) · [Trade-offs](#trade-offs) · [Autonomy & the gradient](#autonomy--the-orbit-gradient) |
| 2. Orbits | [Orbit definitions](#orbit-definitions) · [Boundary & config axes](#the-boundary-criterion--config-axes) · [Write once, reuse upward](#the-scenario-is-written-once-and-reused-upward) |
| 3. Soundness | [The soundness condition](#the-soundness-condition) · [Bidirectional enforcement](#bidirectional-enforcement) |
| 4. Discipline | [Determinism by design](#determinism-by-design) · [Gate specs vs deep specs](#gate-specs-vs-deep-specs) · [Environment hygiene](#environment-hygiene) |
| 5. Context | [Position in the triangle](#position-in-the-triangle) |

## Mental model: atomic orbits

Think of the loop as **electron orbits around a nucleus**. The nucleus = the code.
The orbits = verification levels.

**The essence is domain-agnostic.** An orbit is a **fidelity/reliability level**, and the
*same test case* is re-run unchanged as fidelity rises through three canonical rungs —
**mock → local → deploy** (test after mocking · test on the full thing locally · test after
deploying). Everything below (MSW, browsers, Playwright, docker) is the **web/app instance**
of that ladder; a **backend/batch** instance rides the identical rungs (fixture-mock →
testcontainers → deployed job). The atomic-orbit picture is just the ladder's shape:

- **Inner orbit** = small / spins with little energy / fast and frequent / mostly fake
- **Outer orbit** = large / requires lots of energy / slow and occasional / mostly real

There is no "height axis" and no gradual slide upward. Orbits are **discrete and
separated**; nothing exists between them (quantization). Movement is always a
**quantum jump**.

```text
   ┌──────────────────── Orbit 2 · Deployed ────────────────────────┐
   │   deploy to an ephemeral dev env via IaC → re-run the scenario │
   │                                                                │
   │   ┌────────────── Orbit 1 · Integration ──────────────┐        │
   │   │   spin up the full stack locally → re-run it      │        │
   │   │                                                   │        │
   │   │   ┌────────── Orbit 0 · Mock ──────────┐          │        │
   │   │   │  BE: unit-test logic w/ mocks      │          │        │
   │   │   │  FE: scenario via MSW, no backend  │          │        │
   │   │   │             · code ·               │          │        │
   │   │   └────────────────────────────────────┘          │        │
   │   │              ↑ quantum jump                       │        │
   │   └───────────────────────────────────────────────────┘        │
   │                  ↑ quantum jump                                │
   └────────────────────────────────────────────────────────────────┘

   inner = small · low energy · fast & frequent
   outer = large · high energy · slow & occasional
   between = nothing (no "almost integrated" state exists)
```

## Quantum jump = promotion gate

An electron occupies fixed energy levels only, and moves outward solely by absorbing
**exactly the level difference, all at once**. The mapping is precise:

- All scenarios **green** at the current orbit = energy fully charged.
- Charged → pass the gate → **discrete leap** outward.
- Not charged → stay. There is no partial credit and no in-between orbit.
- The outer the orbit, the higher the bar (more energy) the jump demands.

An agent needs exactly two facts at any moment: **which orbit am I in**, and **is the
energy charged to jump**. That parsimony is what makes the loop automatable.

## Trade-offs

| | Orbit 0 · Mock | Orbit 1 · Integration | Orbit 2 · Deployed |
|---|---|---|---|
| Orbit size / energy | small / low | medium | large / high |
| Spin frequency | every save | before commit / merge | merge / nightly |
| Time per lap | seconds | tens of seconds ~ minutes | minutes ~ tens of minutes |
| Determinism | high | medium | low (can be flaky) |
| Failure diagnosis | clear — my logic | fairly clear — an integration point | murky — code? network? deploy? external? |
| What gets spun up | nothing (in-process) | full local stack (docker) | real dev env (IaC) |
| External dependencies | all mocked | real (testcontainers etc.) | real + real infra |
| Verification question | does the logic behave as intended | does it actually integrate | does it work deployed |

Frequency, speed, determinism, and diagnosability are all **consequences of orbit
size**. Small orbits are cheap so they spin constantly; large orbits are expensive so
they spin rarely and answer only what smaller orbits cannot.

## Autonomy & the orbit gradient

Two things about orbits are **invariant**; everything else is a project parameter.

- **A monotonic gradient.** The lower the orbit, the higher the **agent's autonomy** (fast,
  deterministic, diagnosable — safe to spin unattended); the higher the orbit, the greater
  the **human involvement** (slow, flaky, murky failures). Orbit level is *inversely*
  proportional to autonomy and *directly* proportional to human involvement.
- **Per-WO target orbit** (ceiling) & **per-scenario fidelity floor** (floor). Two duals.
  *Target orbit* is a **WO ceiling** — the highest fidelity a change must charge to before
  it lands. *Fidelity floor* is a **scenario floor** — the *lowest* orbit at which a
  scenario can assert its truth (it needs at least that much reality; e.g. refresh-token
  reuse detection needs a real backend → floor = orbit-1). **A scenario runs at every
  orbit ≥ its floor** (written once, re-run upward, fidelity rising); running it below its
  floor would assert beyond the available fidelity — a false green (see
  [The soundness condition](#the-soundness-condition)). Concretely: **orbit N's suite =
  every scenario with floor ≤ N.** Most scenarios have floor 0 (mock suffices); a security
  or delivery scenario floors at 1 (real stack) or higher. The floor is declared in the
  scenario's header and enforced by the runner + a debt check (below).

**Choosing a floor.** Floor = the minimum orbit where the scenario's promise is
*honestly* verifiable: promise honest in the mock world → **0** · promise about real
machinery (token rotation, live generation, signed URLs) → **1** · promise that exists
only in deployment physics (real-domain cookies, cold starts, CDN behavior) → **2**.
For a multi-case scenario, floor = the **minimum over its cases**; per-case orbit
knowledge lives in spec code (gating), while the declared floor stays coarse — it
exists for pre-boot selection and the debt list, never as a run-plan mirror.

What is **not** fixed — set per project: the exact spin cadence (the Spin-frequency row in
the table above is the typical web/app rhythm, not law) and *where* the human enters (which
orbit stops being agent-autonomous). The methodology fixes only the gradient and the per-WO
target; a project draws its own autonomy cut-line along it.

## Orbit definitions

### Orbit 0 · Mock — the smallest orbit

In-process, zero external dependencies; where the agent spins on every save.
**Backend and frontend spin separately.**

- **Backend** — dependencies (persistence, external APIs) sit behind protocols with
  hand-written mocks. *Assuming* data arrives, does the business logic behave? Logic
  verification — closer to unit tests than to a scenario.
- **Frontend** — MSW fakes the API contracts and the **scenario runs end-to-end with
  the frontend alone**. Scenarios are **first authored here**; every outer orbit
  reuses them verbatim.
- **Backend/batch instance (no frontend).** When a subproject has no UI, the *scenario* is
  authored at orbit 0 as a **fixture-driven end-to-end run** — the pipeline or service
  exercised over injected fixtures with external deps mocked — then reused upward unchanged
  (orbit 1 swaps mocks for testcontainers; orbit 2 runs the deployed job). Same ladder:
  MSW's slot is taken by fixtures, the browser's by the process entrypoint.

### Orbit 1 · Integration — the middle orbit

Drop the mocks; **spin up the full stack locally**. The gate before commit/merge.
The BE and FE that spun separately at orbit 0 are **wired together for the first time
here** — same scenarios, now over a real backend + real persistence + real
integrations. Core question: does what the inner orbit built actually integrate?

### Orbit 2 · Deployed — the largest orbit

**Actually deploy** to a dev environment via IaC; re-run the same scenarios against
the deployed URL. Merge / nightly / on-demand; **human-gated** — its failures have the
worst signal-to-noise (code? network? deploy race? external flakiness?), so it stays
out of the agent's tight loop. Environments are **ephemeral** (per branch/PR, torn
down after): a long-lived shared server pollutes signals with state drift, seed
pollution, and concurrent-run collisions.

### The boundary criterion & config axes

Three rules keep the orbit boundary sharp:

- **The orbit boundary is where the client runs**, not where backing services live —
  orbit-1 = a localhost client (browser, or the process entrypoint in the backend/batch
  instance) driving the suite against the local stack; orbit-2 = the same client driving
  it against the deployed host. **Backing storage (and other managed externals) is an
  orthogonal runtime-config axis**, not an orbit property: a ladder like
  local × filesystem → local × cloud-storage → deployed × cloud-storage keeps the first
  two rungs inside orbit-1.
- **A config axis is real|real; a mock seam is not an axis.** Two real storage backends
  make an axis; a staged/mocked path is not a second real mode — it is the thing the
  orbit boundary already classifies. Mock's only habitat is orbit-0; from orbit-1 the
  external APIs are real too (a live external API at orbit-1 is slow and quota'd — that
  is why orbit-1 is a human-paced gate, not a reason to re-mock the seam). A
  mock-world-only *observation aid* (e.g. injectable staged timing) is orbit-0 rigging
  inside the spec — the real path must no-op it — never a scenario variant.
- **Split, don't pin an axis.** When a surface splits along a config axis, **split the
  scenario**; combinations where the surface is absent are simply **not authored** (a
  surface that doesn't exist at a fidelity gets no scenario there, so there is nothing
  to falsely green). Same-orbit mode branches belong to the **pipeline** (the runner),
  never to scenario metadata — pinning an axis on a scenario invites a combinatorial
  `orbit × mode` matrix that the model exists to avoid.

## The scenario is written once and reused upward

The heart of the model. One scenario, three spins, only fidelity changes:

| Orbit | Frontend | Backend | Execution form |
|---|---|---|---|
| 0 | scenario via MSW ✅ | mock-based unit tests (independent) | FE alone, BE not wired |
| 1 | scenario ✅ | scenario ✅ | full local stack |
| 2 | scenario ✅ | scenario ✅ | deployed dev env |

(The columns are the web/app instance; a backend-only instance collapses to a single
**scenario** column — the fixture-driven run — reused across the same three rows.)

If each level ran *its own* tests, they would be three test suites — not orbits. The
identity of the scenario across fidelities is what makes "green here predicts green
there" a rational inference, and it imposes a **freeze discipline**: the suite must be
final before orbit 1 starts; any change after that is a methodology finding recorded
as a dated amendment to this law (a reviewed commit — git history is the changelog),
not a silent edit.

## The soundness condition

The gate's inference is:

> all scenarios green ⇒ nothing we promised is broken.

That implication is **only valid if the suite covers all the promises** — i.e. if the
scenario doc is a **total projection** of the requirement specs
([coverage contracts](documentation.md#coverage-contracts--why-totality-is-load-bearing)).
A suite with coverage holes produces **false greens**: the one failure an autonomous
loop cannot detect from inside, because its own instrument reads "safe." A flaky red
costs a lap; a false green ships a broken promise and *tells the agent it didn't*.

Consequences:

- Coverage work (tracing requirements to scenarios) is **gate work**, not test
  hygiene — an uncovered requirement disarms the jump for *everything*.
- The gate is only as strong as the fold: requirements that never reached the spec
  docs can't reach the suite (why the [three-way landing](execution.md#active-the-wo-loop)
  is atomic).
- "N tests green" is a **claim about the traceability chain**, not about the number N.

## Bidirectional enforcement

Totality cannot be asserted once; it is held by standing rules, one per direction, plus
a floor-reach guard:

```text
   feature docs ──(1) coverage──▶ scenario doc ──(2) adoption──▶ runtime suite
                                        │
                                   (3) floor reach ──▶ CI orbits

   (1) ORPHAN-DOC RULE — every leaf feature doc (features/<feature>/*.md, one
       testable promise each) is linked by ≥1 scenario. A leaf with no link blocks
       the gate. (There is no traceability matrix over requirement groups: group
       IDs are killed — the feature doc's path IS the address, and coverage is
       measured leaf→scenario, M:N.)
   (2) ORPHAN-SPEC RULE — every runtime spec belongs to a scenario row in the SoT.
       A spec with no row is a rot risk and blocks the gate.
   (3) DEBT (floor-reach) — every declared floor must be exercised by some orbit
       the pipeline actually runs. A floor above the CI's max orbit is VISIBLE DEBT
       (listed, like a pending spec), never a silent skip. It clears for free when
       the pipeline gains that orbit.
```

Rule (2) was earned twice: a pre-orbit
spec pinned to a route went silently red for days after a UX refactor (it had no
scenario row, so nothing re-ran it deliberately); and a later auth-gating change
landed specs outside the scenario doc, which a review then had to reconcile. All
directions are **greppable/mechanical** — spec titles carry scenario IDs; scenarios
link feature-doc paths; the runner knows its orbit — so a gate checks them without
human review (e.g. a project's scenario-sync check script).

**CI and the orbits.** The canonical mapping of gate stages: the PR gate runs
**orbit-0** (fast, deterministic); a human runs **orbit-1** locally before merge (real
externals make it slow and quota'd); CI crosses the boundary — merge → deploy → the
**orbit-2** suite against the deployed host. So the CI orbit set is **{0, 2}**, and
floor-1 debt clears when orbit-2 joins CI — never by CI adopting orbit-1.

**The false-green rule (why (1) and (3) both exist).** A gate's green means "nothing we
promised is broken" *only* if the suite is a total projection (rule 1) **and** every
assertion actually ran at a fidelity that makes it true (rule 3). The two failure modes
are symmetric: rule (1) catches a promise with **no test**; rule (3) catches a test that
**never runs where it would be real**. A scenario floored at orbit-1 but never run above
orbit-0 is not a green — it is *unrun*, and must read as debt, not as safe. Reliability
must stay **within** fidelity: never let a low-orbit green claim a higher orbit's
assurance. (Corollary of the
[split-don't-pin rule](#the-boundary-criterion--config-axes): a surface that doesn't
exist at an orbit's fidelity gets no scenario there, so there is nothing to falsely
green.)

## Determinism by design

Orbit 0's premise is "fast & frequent"; these rules keep it true. They are **design
requirements on the product**, not test-side workarounds:

- **No sleeps — injectable staged timing.** Any staged/animated behavior must expose a
  test-time clock hook (delays injectable to 0, or held at a value when a spec asserts
  the transient state). Without it, a realistic suite drifts to minutes per lap and
  the inner orbit stops spinning. Assertions await *state*, never wall time.
- **Pinnable randomness.** Any randomized presentation (variant pools, rotations) must
  be pinnable via a test hook; specs stay **variant-agnostic** (assert the wrapper/
  contract, not the variant) unless pinning is the point.
- **Injectable fixtures at the same seam as reality.** Specs may inject seed data
  through a record/replay seam so count/sort assertions hold identically at orbit 0
  (mocked) and orbit 1 (real data) — the scenario stays unchanged across the jump.

## Gate specs vs deep specs

Within one orbit, not every spec runs every lap:

- **Gate specs** — the every-lap set; seconds; what "spin" means day to day.
- **Deep specs** — expensive, high-fidelity assertions (e.g. heavy rendering
  pipelines, minutes per run). They belong to the **pre-jump charge check**, not the
  every-save lap — otherwise the inner orbit's spin frequency degrades and the whole
  model's premise fails.

Declare the tier in the spec (or its scenario row); an undeclared expensive spec is a
slow leak in the inner orbit.

## Environment hygiene

Findings that generalize, earned by application:

- **Don't reuse one dev server across a heavy suite.** Memory-accumulating pages
  (WASM, software-GL) eventually kill a shared server mid-run and everything after
  cascades into connection noise. **Batch the heavy specs and restart the server
  between batches**; light specs run together unbatched. The batched runner is
  portable — CI will hit the same wall.
- **Per-page invariants = a generated loop, not copy-paste.** Shell invariants
  asserted on every page should be a `for (page of PAGES) test(...)` loop emitting N
  separate tests — per-page red isolation without duplicated bodies. This is the
  runtime shape of the scenario doc's sub-case numbering (`Snnn.1..4`).
- **Orbit-2 environments are ephemeral, always** (see the orbit definition) — the
  rule earns its place here because every violation so far produced dirty signals.

## Position in the triangle

Orbit engineering is the third vertex of the Factory OS loop
([README](README.md#the-triangle)):

- **Consumes** the scenario doc — a total projection maintained by the Documentation
  loop; that totality is precisely what the gate's soundness spends.
- **Gates** the Execution loop — a WO spins its inner orbit continuously and must charge to
  its **target orbit** to land, and the **BR commit condition includes "suite green"** at
  the BR's target orbit; a quantum jump is thus the verification half of every promotion
  the project makes.
- **Returns findings** — any spec that can't survive an orbit unchanged, any
  environment failure, any coverage hole becomes a dated amendment to this document
  (a reviewed commit — git history is this law's changelog) and, when it changes a
  project's documented truth, a CL row through that project's normal path.

See also: [`documentation.md`](documentation.md) for the scenario species and coverage
contracts, [`execution.md`](execution.md) for where each gate sits in the WO/BR flow.
