# Orbit Engineering — verification across environments

> Last updated: 2026-11-30

## TL;DR

A loop-engineering methodology for autonomous agent workflows: **author each scenario
once, then re-verify it unchanged in progressively more realistic environments**
(orbits), promoting only by discrete, fully-green **quantum jumps**. Its load-bearing
addition is the **soundness condition** — a gate means anything only if the suite is a
*total projection* of the requirements — plus the enforcement rules that keep it total.

> Each project documents its verification process, including the tests and
> static analysis it uses. Orbit engineering is one way to organize verification
> when a project needs to check the same behavior across environments.

**Use this when:**
- defining the done-gate of a WO, PR, or BR
- authoring or reviewing scenario specs (what may they assume? what must they expose?)
- a suite got slow, flaky, or green-but-wrong — the failure taxonomy is here

**Don't use this for:**
- where scenarios *live* and their numbering law → [`documentation.md`](documentation.md#s--scenario-tests)
- BR/WO lifecycle mechanics → [`execution.md`](execution.md)

## Table of Contents

| Phase | Section |
|-------|---------|
| 1. Model | [Mental model: atomic orbits](#mental-model-atomic-orbits) · [Quantum jump = promotion gate](#quantum-jump--promotion-gate) · [Trade-offs](#trade-offs) · [Autonomy & the gradient](#autonomy--the-orbit-gradient) |
| 2. Orbits | [Orbit definitions](#orbit-definitions) · [The self-mock rule](#the-self-mock-rule) · [Boundary & config axes](#the-boundary-criterion--config-axes) · [Write once, reuse upward](#the-scenario-is-written-once-and-reused-upward) |
| 3. Soundness | [The soundness condition](#the-soundness-condition) · [Bidirectional enforcement](#bidirectional-enforcement) |
| 4. Discipline | [Determinism by design](#determinism-by-design) · [Gate specs vs deep specs](#gate-specs-vs-deep-specs) · [Environment hygiene](#environment-hygiene) |
| 5. Context | [Position in the triangle](#position-in-the-triangle) |

## Mental model: atomic orbits

Think of the loop as **electron orbits around a nucleus**. The nucleus = the code.
The orbits = verification levels.

**The essence is domain-agnostic.** An orbit is a **fidelity/reliability level**, and the
*same test case* is re-run unchanged as fidelity rises. Projects that adopt
orbit engineering define levels that fit how they deliver their product. The
standard web-service example is **mock → local → remote non-production →
production**. In that example, orbit 2 may contain zero or more
ordered promotion stages (`2.1` dev · `2.2` QA · `2.3` staging are conventional examples);
a low-blast-radius MVP may leave orbit 2 empty and jump directly from local to production.
**Why four, and why that is not a law.** The canonical four mirror a *web service's
release path* — fake → local stack → staging → production. That is a description of one
product's shape, not a truth derived from the model, so a product with a different shape
has a different set. What every instance shares is the ordering and the write-once rule;
the count and the names are the instance's own:

| product shape | its orbits |
|---|---|
| **web / app** | 0 mock (MSW, browsers) → 1 local full stack → 2 remote non-production → 3 production |
| **backend / batch** | 0 fixture-mock → 1 testcontainers → 2 remote job → 3 production job |
| **distributable library / CLI** | the artifact locally → a foreign host whose machinery the maintainer does not control — often **two**, since nothing is deployed |

Everything below (MSW, browsers, Playwright, docker) is the web/app instance. The
atomic-orbit picture is just the shape they share:

- **Inner orbit** = small / spins with little energy / fast and frequent / mostly fake
- **Outer orbit** = large / requires lots of energy / slow and occasional / mostly real

There is no "height axis" and no gradual slide upward. Orbits are **discrete and
separated**; nothing exists between them (quantization). Movement is always a
**quantum jump**.

```text
   ┌─────────────────────── Orbit 3 · Production ───────────────────────┐
   │   run against the real production service                          │
   │                                                                    │
   │   ┌───────────── Orbit 2 · Remote non-production ──────────────┐   │
   │   │  0..N stages: 2.1 dev · 2.2 QA · 2.3 staging               │   │
   │   │                                                            │   │
   │   │   ┌────────────── Orbit 1 · Integration ──────────────┐    │   │
   │   │   │  spin up the full stack locally → re-run it       │    │   │
   │   │   │                                                   │    │   │
   │   │   │   ┌──────── Orbit 0 · Mock ─────────┐             │    │   │
   │   │   │   │ BE logic + FE scenario via MSW  │             │    │   │
   │   │   │   │            · code ·             │             │    │   │
   │   │   │   └─────────────────────────────────┘             │    │   │
   │   │   └───────────────────────────────────────────────────┘    │   │
   │   └────────────────────────────────────────────────────────────┘   │
   └────────────────────────────────────────────────────────────────────┘

   inner = small · low energy · fast & frequent
   outer = large · high energy · slow & occasional
   between = nothing (no "almost integrated" state exists)
```

The nesting shows fidelity, not a mandatory release pipeline. An MVP can make the
explicit quantum jump **orbit 1 → orbit 3**. As consequences grow, the project may
occupy orbit 2 with one or more promotion stages without changing the scenarios.
The decimal labels order stages *within* orbit 2; they are not new fidelity floors.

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

| | Orbit 0 · Mock | Orbit 1 · Integration | Orbit 2 · Remote non-prod | Orbit 3 · Production |
|---|---|---|---|---|
| Orbit size / energy | small / low | medium | large / high | largest / highest |
| Spin frequency | every save | before commit / merge | merge / nightly | release / post-deploy |
| Time per lap | seconds | tens of seconds ~ minutes | minutes ~ tens of minutes | minutes ~ tens of minutes |
| Determinism | high | medium | low (can be flaky) | lowest; live state is real |
| Failure diagnosis | clear — my logic | fairly clear — an integration point | murky — code? network? deploy? external? | murky + operational impact |
| What gets spun up | nothing (in-process) | full local stack (docker) | remote dev/QA/staging, when configured | the production service |
| External dependencies | all mocked | real (testcontainers etc.) | real + real infra | real + production identity/data |
| Verification question | does the logic behave as intended | does it actually integrate | does it work remotely | does the released service work |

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
  scenario's header and enforced by the runner + a debt check (below). **Floors are whole
  orbit numbers only.** A floor-2 scenario runs at every configured `2.x` stage and again
  at orbit 3; a decimal stage never becomes scenario metadata. When orbit 2 is empty, the
  orbit-3 run still honestly exercises floor-2 scenarios.

**Choosing a floor.** Floor = **the innermost orbit at which the scenario's promise is
*honestly* verifiable** — where the machinery the promise is about first becomes real. The
rule is relative to the project's orbits, never to a number: where a project's orbit 0
already runs that machinery, the promise floors at **0** there and at 1 on the canonical
four. On the canonical four it reads: promise honest in the mock world → **0** · promise about real
machinery (token rotation, live generation, signed URLs) → **1** · promise that exists
only in remote deployment physics (cold starts, managed identity, CDN behavior) → **2** ·
promise about the production serving boundary itself (domain/configuration) → **3**.
For a multi-case scenario, floor = the **minimum over its cases**; per-case orbit
knowledge lives in spec code (gating), while the declared floor stays coarse — it
exists for pre-boot selection and the debt list, never as a run-plan mirror.

What is **not** fixed — set per project: the exact spin cadence (the Spin-frequency row in
the table above is the typical web/app rhythm, not law), *where* the human enters (which
orbit stops being agent-autonomous), and **which orbits exist and what each one means**.
The methodology fixes only the gradient and the per-WO target; a project draws its own
autonomy cut-line along it.

**Defining a project's orbits.** Use levels that match the product's actual
delivery boundaries. Six rules apply to every orbit setup:

1. **Orbits are totally ordered by rising fidelity.**
2. **Each orbit is defined by what is *real* at it.** An orbit with nothing real that the
   orbit inside it lacks is not an orbit — leave it empty.
3. **Reality is cumulative — it never goes backwards.** Once machinery a promise depends
   on is real at some orbit, **no outer orbit may fake, stub or remove it.** Rising
   fidelity is not an aggregate score to be balanced: an orbit that makes payments real by
   making the database fake is not outside the one below it, and the whole write-once
   inference collapses if it is treated as such. A scenario honestly floored at N must stay
   honestly verifiable at every orbit above N — that inference is the only reason `floor ≤
   N` selection means anything.
4. **The declared set accounts for every materially distinct delivery boundary the product
   actually has.** A boundary a project chooses not to occupy is left **visibly empty** —
   named, and carried as debt — never defined out of existence. Omitting production from
   the declaration does not make a deployed service's production boundary stop existing;
   it only stops the debt check from seeing it.
5. **An orbit means the same thing on every machine that runs it**, or its number has
   stopped carrying information.
6. Write-once/re-run-outward and the quantum jump are unchanged.

If a project uses orbits, its **verification process** says what is real at
each level and when to run its checks. A project can use SF's standard levels
and choose its own schedule.

**Default orbit schedule:** Run the first level of checks when you save a
change. If the project has a second level, run those checks on the pull
request. A project can cite this schedule in its verification documentation.
If it defines its own levels, describe them so readers know what a scenario's
`floor:` means.

At orbit 3, the cut-line is a function of both the product's maturity and the particular
change's risk:

```text
required human involvement = product-maturity baseline + change risk
```

The relationship is monotonic: as production consequences grow, human ownership cannot
decrease without a new explicit risk ruling. A useful example — not a universal
lifecycle — is:

| Product maturity | Example orbit-3 posture |
|---|---|
| Pre-user MVP | Agent deploys, verifies, diagnoses, and rolls back autonomously within guardrails |
| Early users | Agent deploys automatically; a human is notified and owns ambiguous or irreversible decisions |
| Growing product | Agent prepares and executes; a human approves production promotion |
| Mature / high-stakes | Human owns release timing, approval, migrations, and irreversible recovery; the agent performs bounded mechanical work |

More human ownership does **not** mean more manual command entry. Short-lived CI identity
should keep performing repeatable deployment work; what moves toward the human is authority
over timing, intent, and consequential or irreversible decisions. Maturity is measured by
consequences — active users, irreplaceable data, revenue or service obligations,
material traffic/cost, and concurrency of deployers — not elapsed calendar time
alone.

## Orbit definitions

### Orbit 0 · Mock — the smallest orbit

> **The name describes the canonical instance, not the law.** An orbit is defined by what
> is *real* at it, and "mock" is only what is usually cheapest at the innermost orbit of a
> web/app product. **Whether a given collaborator is mocked is a per-scenario,
> per-component decision, orthogonal to orbit** — a project whose orbit 0 runs the real
> component is making a legitimate choice, not a category error. What makes an orbit inner
> is that it is cheap and fast, never that it is fake.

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
  (orbit 1 swaps mocks for testcontainers; orbit 2 runs the remote non-production job
  when configured; orbit 3 runs the production-safe form). Same orbits: MSW's slot is
  taken by fixtures, the browser's by the process entrypoint.
- **Distributable library / CLI instance (no deployment).** A product users *install* has
  no production orbit to charge to, and both outer canonical orbits describe a deployment
  that never happens. Its fidelity axis is usually **where the artifact runs and on whose
  machinery** — in-process → the shipped artifact on the maintainer's machine → a foreign
  host whose kernel and filesystem the maintainer does not control. Two or three orbits,
  recorded per the rule above rather than folded onto canonical numbers they do not fit.

### The self-mock rule

Mocking a **dependency** is ordinary: the logic under test stays real, only the
integration is faked, and a written contract keeps the fake honest.

Mocking **part of your own system** is a different act, because the mock and the real
component share no logic — so a green inner orbit transfers nothing outward. It is
admissible only when **both** hold:

1. **the seam has a written protocol contract**, not merely an interface in code; and
2. **one conformance suite runs against both** the mock and the real component, so
   divergence is caught by the suite rather than discovered at the orbit outside it.

Absent either, drop the mock and pay the real component's cost. **Protocol thickness is
the deciding evidence**: a thin seam makes both the mock and its conformance suite cheap;
a fat one is the signal to abandon the mock rather than invest in it.


### Orbit 1 · Integration — the middle orbit

Drop the mocks; **spin up the full stack locally**. The gate before commit/merge.
The BE and FE that spun separately at orbit 0 are **wired together for the first time
here** — same scenarios, now over a real backend + real persistence + real
integrations. Core question: does what the inner orbit built actually integrate?

### Orbit 2 · Remote non-production

**Actually deploy** away from the workstation; re-run the same scenarios against a
non-production URL. A project may configure zero or more ordered stages here. `2.1`
dev, `2.2` QA, and `2.3` staging are conventional labels, not mandatory universal
environments. Every configured stage reuses the integer-floor suite unchanged.

Merge / nightly / on-demand is typical. Failures have worse signal-to-noise (code?
network? deploy race? external flakiness?), so this orbit stays out of the agent's
tight loop. Test stages are ephemeral by default (per branch/PR, torn down after):
a long-lived shared server can pollute signals with state drift, seed pollution, and
concurrent-run collisions.

### Orbit 3 · Production — the largest orbit

Run the unchanged, production-safe scenario suite against the real production service after
deployment. Production adds identity, domain, release-configuration, durable-state, and
serving-boundary physics that a non-production host cannot reproduce completely.
Assertions use designated synthetic identities/data, remain non-destructive, and stop
rather than attempt ambiguous repair.

A project with an explicitly low production blast radius may authorize an agent-automated
**orbit 1 → orbit 3** MVP jump when rollback, backup, audit, cost limits, least-privilege
short-lived deployment identity, and a human kill switch are live. As the maturity baseline
or change risk rises, the project occupies one or more orbit-2 stages and moves orbit-3
authority toward humans according to the gradient above.

### The boundary criterion & config axes

Three rules keep the orbit boundary sharp:

- **The orbit boundary is where the client runs**, not where backing services live —
  orbit-1 = a localhost client (browser, or the process entrypoint in the backend/batch
  instance) driving the suite against the local stack; orbit-2/3 = the same client driving
  it against a remote non-production/production host. **Backing storage (and other managed
  externals) is an
  orthogonal runtime-config axis**, not an orbit property: a split like
  local × filesystem → local × cloud-storage → deployed × cloud-storage keeps the first
  two orbits inside orbit-1.
- **A config axis is real|real; a mock seam is not an axis.** Two real storage backends
  make an axis; a staged/mocked path is not a second real mode — it is the thing the
  orbit boundary already classifies. On the canonical instance, mock's only habitat is
  orbit-0 and from orbit-1 the external APIs are real too (a live external API at orbit-1 is slow and quota'd — that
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

Run the same scenario at each applicable level. Only the environment's
fidelity changes. Here's the four-level web-service example:

| Orbit | Frontend | Backend | Execution form |
|---|---|---|---|
| 0 | scenario via MSW ✅ | mock-based unit tests (independent) | FE alone, BE not wired |
| 1 | scenario ✅ | scenario ✅ | full local stack |
| 2 | scenario ✅ | scenario ✅ | every configured remote non-production stage |
| 3 | scenario ✅ | scenario ✅ | production-safe run against the production service |

(The columns are the web/app instance; a backend-only instance collapses to a single
**scenario** column — the fixture-driven run — reused across the occupied rows.)

If each level ran *its own* tests, they would be separate test suites — not orbits. The
identity of the scenario across fidelities is what makes "green here predicts green
there" a rational inference, and it imposes a **freeze discipline**: the suite must be
final before the first orbit outside the authoring one starts (orbit 1 on the canonical
instance); any change after that is a methodology finding recorded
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

**CI and the orbits.** A mature pipeline commonly maps PR → orbit 0, local pre-merge
verification → orbit 1, CI non-production promotion(s) → orbit 2, and approved release
plus post-deploy verification → orbit 3. A low-blast-radius MVP may intentionally omit
orbit 2, making its CI orbit set **{0, 3}** — there, floor-1 and floor-2 debt clears
when the orbit-3 suite runs (in general, a floor's debt clears when the pipeline
gains **that** orbit); never relabel a lower-fidelity run to hide an omitted orbit.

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
- **Disposable orbit-2 stages are ephemeral by default** (see the orbit definition) —
  long-lived shared stages require an explicit reason because accidental reuse produces
  dirty signals. Orbit 3 is durable by definition.

## Position in the triangle

For a project that adopts it, orbit engineering provides the verification
vertex of the Factory OS loop
([README](README.md#the-triangle)):

- **Consumes** the scenario doc — a total projection maintained by the Documentation
  loop; that totality is precisely what the gate's soundness spends.
- **Gates** the Execution loop — a WO spins its inner orbit continuously and must charge to
  its **target orbit** to land, and the **BR done gate includes "suite green"** at
  the BR's target orbit (where the project keeps a suite — see the banner up top); a
  quantum jump is thus the verification half of every promotion the project makes.
- **Returns findings** — any spec that can't survive an orbit unchanged, any
  environment failure, any coverage hole becomes a dated amendment to this document
  (a reviewed commit — git history is this law's changelog) and, when it changes a
  project's documented truth, a CL row through that project's normal path.

See also: [`documentation.md`](documentation.md) for the scenario species and coverage
contracts, [`execution.md`](execution.md) for where each gate sits in the WO/BR flow.
