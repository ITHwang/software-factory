# Orbit Engineering

> ⚠️ **Draft — not a reference.** This is an early, rough draft. It is still abstract and exploratory, and should **not** be treated as a settled or authoritative document. Concepts, names, and structure are likely to change.

---

> A loop-engineering methodology for autonomous agent workflows: **re-verify the same scenario in progressively more realistic environments.** The two key words are **orbit** and **quantum jump**.

---

## Mental Model: Atomic Orbits

Think of the loop as **electron orbits around a nucleus**. The nucleus = our code. The orbits = test levels.

- **Inner orbit** = small / spins with little energy / fast and frequent / mostly fake
- **Outer orbit** = large / requires lots of energy / slow and occasional / mostly real

Don't think in terms of a "height axis." It is not a spiral that gradually slides upward. The orbits are **discrete and separated**, and you cannot exist in between them (quantization). Movement is always a **quantum jump**.

```
   ┌──────────────────── Orbit 2 · Deployed ────────────────────┐
   │   Deploy to a dev environment via IaC → re-run scenario      │
   │                                                             │
   │   ┌─────────────── Orbit 1 · Integration ──────────────┐    │
   │   │   Spin up the full stack locally → re-run scenario   │    │
   │   │                                                     │    │
   │   │   ┌──────────── Orbit 0 · Mock ──────────────┐      │    │
   │   │   │   BE: unit-test the API with mock objects    │      │    │
   │   │   │   FE: scenario test via MSW (BE not wired)   │      │    │
   │   │   │                · code ·                    │      │    │
   │   │   └────────────────────────────────────────────┘      │    │
   │   │              ↑ quantum jump                          │    │
   │   └──────────────────────────────────────────────────────┘    │
   │                  ↑ quantum jump                               │
   └─────────────────────────────────────────────────────────────────┘

   Inner = small orbit · low energy · fast & frequent
   Outer = large orbit · high energy · slow & occasional
   Between orbits = quantum jump (discrete leap on gate pass, no intermediate orbit)
```

---

## Quantum Jump = Promotion Gate

In real quantum mechanics, an electron can only exist at fixed energy levels (orbits) and cannot occupy the space between them. To move to an outer orbit, it must **absorb exactly the energy of the level difference, all at once** — it cannot slide up gradually. If it lacks the energy, it simply stays in its current orbit.

This maps precisely onto loop promotion:

- All tests **green** at Orbit 0 = energy fully charged
- Once charged, pass the gate → **discrete leap** to the next orbit
- If incomplete, it just stays put. There is **no intermediate state like "almost integrated."**
- The outer the orbit, the more energy (a higher passing bar) the jump requires.

The agent only needs to know two things: **"which orbit am I in"** and **"is the energy charged to jump up."**

---

## Trade-offs

| | Orbit 0 · Mock | Orbit 1 · Integration | Orbit 2 · Deployed |
|---|---|---|---|
| Orbit size / energy | small / low | medium | large / high |
| Spin frequency | every save | before commit / merge | merge / nightly |
| Time per lap | seconds | tens of seconds ~ minutes | minutes ~ tens of minutes |
| Determinism | high (deterministic) | medium | low (can be flaky) |
| Failure diagnosis | clear — my logic | fairly clear — integration point | murky — code? network? deploy? external? |
| What gets spun up | nothing (in-process) | full stack locally (docker) | real dev env (IaC) |
| External dependencies | all mocked | real (testcontainers, etc.) | real + real infra |
| Verification question | does the logic behave as intended | does it actually integrate | does it work in a deployed env |

Frequency, time, determinism, and diagnosis difficulty are all **consequences of orbit size**. Small orbits are cheap, so they spin often; large orbits are expensive, so they spin rarely.

---

## Orbit Definitions

### Orbit 0 · Mock — the smallest orbit

In-process, zero external dependencies. Where the agent spins on every save. **Backend and frontend spin separately.**

- **Backend** — Abstract dependencies (persistence, external APIs, etc.) behind a Protocol / ABC and plug in hand-written mock objects. **Assuming** data came back fine from persistence, check only whether the business logic behaves as intended. This is **logic verification**, not a scenario (closer to a unit test).
- **Frontend** — Use MSW to fake responses and run the **scenario end-to-end with the frontend alone, no backend**. The scenario is **first authored here**, and the outer orbits reuse it.

### Orbit 1 · Integration — the middle orbit

Drop the mocks and **spin up the full stack locally**. A gate before commit / merge.

- The BE and FE that spun separately at Orbit 0 are **wired together for the first time here**.
- Re-run Orbit 0's frontend scenario, this time on top of a **real backend + real persistence + real external integration**.
- Core question: does the API built in the inner orbit actually work up here? Does it pull data correctly from persistence and external APIs and integrate?

### Orbit 2 · Deployed — the largest orbit

**Actually deploy** to a dev environment via IaC, then run the same scenario again. merge / nightly / on-demand.

- Being the outermost orbit, it's slow and failures are murky (my bug? network? external flakiness? deploy race?). Worst signal-to-noise ratio → keep it out of the agent's tight loop and treat it as a human-gated promotion gate.
- The environment must be **ephemeral**. A long-lived shared server gives dirty signals via state drift, concurrent-run collisions, and seed pollution. Spin up an isolated env per branch / PR and tear it down.

---

## The Scenario Test Is Written Once and Reused Upward

The heart of the orbit metaphor. The same scenario spins three times, only changing orbit.

| Orbit | Frontend | Backend | Scenario execution form |
|---|---|---|---|
| Orbit 0 | scenario via MSW ✅ | mock API unit test (independent) | FE only, BE not wired |
| Orbit 1 | scenario ✅ | scenario ✅ | both — full stack locally |
| Orbit 2 | scenario ✅ | scenario ✅ | both — dev deployed env |

The scenario definition itself is written once at Orbit 0 (frontend), and Orbits 1·2 **re-run the same thing, changing only fidelity**. That is what makes "the same scenario switches orbits" hold true. If they were three tests doing their own thing, they'd just be three tests — not orbits.