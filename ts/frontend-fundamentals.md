# Frontend Fundamentals

> Last updated: 2026-06-20

## TL;DR

Toss's four code-quality pillars — readability, predictability, cohesion, coupling — distilled into rules and before/after refactors for reviewing and rewriting React/TS code.

**Use this when:**
- reviewing or refactoring a component, Hook, or module and deciding how to split, name, co-locate, or decouple it
- a change "leaks" — one edit forces edits in unrelated places, or breaks something far away
- naming, return types, or hidden side effects make code hard to trust at a glance

**Don't use this for:**
- stack, tooling, and project conventions (Vite, Tailwind, state separation) → `./react-guidelines.md`
- how to test the result → `./react-tests.md`

## Table of Contents

| Phase | Section |
|-------|---------|
| 1. Core idea | [The Principle](#the-principle) |
| 2. Pillars | [Readability](#readability), [Predictability](#predictability), [Cohesion](#cohesion), [Coupling](#coupling) |
| 3. Synthesis | [How the Pillars Relate](#how-the-pillars-relate) |

## The Principle

Code that is easy to change is first easy to read. The four pillars are four angles on changeability:

| Pillar | One line |
|--------|----------|
| Readability | Reduce the context a reader must hold at once. |
| Predictability | Match a developer's expectation to the code's actual behavior. |
| Cohesion | Things that change together live together — one change, one edit site. |
| Coupling | Confine the blast radius of a change. |

Cohesion and coupling are two sides of one axis: **the unit of change.** Gather what changes together; cut what changes apart. None of these is absolute — each tool trades off against the others, so apply only as much as a given piece of code needs.

See also: [Frontend Fundamentals](https://frontend-fundamentals.com/code-quality/en/), [toss/frontend-fundamentals](https://github.com/toss/frontend-fundamentals).

## Readability

> Reduce the context a reader must hold at once.

### Separate code that doesn't run together

If two cases never run at the same time, don't interleave them in one component. Collapse the branch at the top and let each child own one case.

```tsx
// Before — viewer/admin logic interleaved in useEffect and return
function SubmitButton() {
  const isViewer = useRole() === "viewer";
  useEffect(() => {
    if (isViewer) return;
    showButtonAnimation();
  }, [isViewer]);
  return isViewer ? (
    <TextButton disabled>Submit</TextButton>
  ) : (
    <Button type="submit">Submit</Button>
  );
}

// After — branch once, each child owns its case
function SubmitButton() {
  const isViewer = useRole() === "viewer";
  return isViewer ? <ViewerSubmitButton /> : <AdminSubmitButton />;
}

function AdminSubmitButton() {
  useEffect(() => {
    showButtonAnimation(); // structurally guaranteed to run only for admins
  }, []);
  return <Button type="submit">Submit</Button>;
}
```

Don't over-split: only break out a component when the per-case logic genuinely diverges.

See also: [separating non-concurrent code](https://frontend-fundamentals.com/code-quality/en/code/examples/submit-button.html).

### Abstract implementation details

Hide detail at the right unit. The tool depends on *what* you're hiding.

| Tool | Hides | Use when |
|------|-------|----------|
| Wrapper component | a JSX tree | wrapping a whole tree in a condition, layout, or guard |
| HOC | the component itself | applying one capability across many components |
| Extracted component | a chunk of logic + UI | peeling a long, complex screen apart |
| Custom Hook | values/logic, no UI | reusing state, computation, or subscription logic |

When detail should also control rendering, a Wrapper fits — e.g. a guard that redirects already-logged-in users away and shows the page only to guests. Name it for what it does (`GuestOnlyGuard`), not the generic `AuthGuard`, which conventionally means the opposite (let only authenticated users through):

```tsx
function GuestOnlyGuard({ children }) {
  const status = useCheckLoginStatus();
  useEffect(() => {
    if (status === "LOGGED_IN") location.href = "/home";
  }, [status]);
  return status !== "LOGGED_IN" ? children : null;
}
```

If every caller of a Hook ends up doing the same `return null`, that's a signal to promote it to a Wrapper.

See also: [abstracting implementation details](https://frontend-fundamentals.com/code-quality/en/code/examples/login-start-page.html).

### Split functions merged by logic-kind

Don't group by *kind* of logic (all query params, all state) — group by concern. A single "manage every query param" Hook keeps growing, and a component that only reads `cardId` still subscribes to the whole object.

```tsx
// One concern per Hook
export function useCardIdQueryParam() {
  const [cardId, _setCardId] = useQueryParam("cardId", NumberParam);
  const setCardId = useCallback((cardId: number) => {
    _setCardId(cardId, "replaceIn"); // singular useQueryParam: pass the value, not an object
  }, [_setCardId]);
  return [cardId ?? undefined, setCardId] as const;
}
```

The performance reason: **a component re-renders when the state, context, or external-store subscription its Hook uses updates** — React doesn't track which fields you read. So if a Hook bundles unrelated query params into one object, a change to any field re-renders every consumer, even one that only cares about a different field. Split Hooks by concern so each component subscribes only to the value it uses. (Values that move together, like `dateFrom`/`dateTo`, stay together.)

See also: [splitting functions merged by logic-kind](https://frontend-fundamentals.com/code-quality/en/code/examples/use-page-state-readability.html).

### Name complex conditions

Give multi-step boolean logic a name; the final `return` then reads as intent.

```tsx
const matchedProducts = products.filter((product) =>
  product.categories.some((category) => {
    const isSameCategory = category.id === targetCategory.id;
    const isPriceInRange = product.prices.some(
      (price) => minPrice <= price && price <= maxPrice
    );
    return isSameCategory && isPriceInRange;
  })
);
```

Name a condition when it spans several lines, is reused, or needs independent testing. Skip it for trivial logic (`arr.map((x) => x * 2)`). A name is a summary, so it carries responsibility: if the name lies about what it checks, the reader is misled worse than with no name — which leads into [Predictability](#predictability).

See also: [naming complex conditions](https://frontend-fundamentals.com/code-quality/en/code/examples/condition-name.html).

### Name magic numbers

A bare number hides both meaning and unit.

```ts
const ANIMATION_DELAY_MS = 300;
await delay(ANIMATION_DELAY_MS);

const TIMEOUT_MS = 5_000;        // unit in the name; _ separates digits
const MAX_UPLOAD_BYTES = 10_485_760;
```

Encode meaning in the name and unit in the suffix (`_MS`, `_SEC`, `_MB`) — time libraries differ by unit and silently cause 1000× bugs. Use numeric separators (`_`) for digit grouping.

See also: [naming magic numbers](https://frontend-fundamentals.com/code-quality/en/code/examples/magic-number-readability.html).

### Read top-to-bottom, left-to-right

Minimize the eye/context jumps a reader makes to answer "why".

Inline a simple policy instead of chasing it across helpers:

```tsx
// Before — answering "why is Invite disabled?" jumps across three places:
// policy.canInvite → getPolicyByRole → POLICY_SET
function Page() {
  const user = useUser();
  const policy = getPolicyByRole(user.role);

  return (
    <div>
      <Button disabled={!policy.canInvite}>Invite</Button>
      <Button disabled={!policy.canView}>View</Button>
    </div>
  );
}

function getPolicyByRole(role) {
  const policy = POLICY_SET[role];
  return {
    canInvite: policy.includes("invite"),
    canView: policy.includes("view"),
  };
}

const POLICY_SET = {
  admin: ["invite", "view"],
  viewer: ["view"],
};
```

```tsx
// After — for a simple policy, inline it so the answer is right there
function Page() {
  const user = useUser();
  const policy = {
    admin: { canInvite: true, canView: true },
    viewer: { canInvite: false, canView: true },
  }[user.role];

  return (
    <div>
      <Button disabled={!policy.canInvite}>Invite</Button>
      <Button disabled={!policy.canView}>View</Button>
    </div>
  );
}
```

(Extract it when the policy is genuinely complex or reused. Two caveats: indexing by `user.role` yields `undefined` for an unexpected role, so type the map as `Record<Role, Policy>` — or use `satisfies` — and handle the miss. And watch reference identity: an object built inside a component is new each render — fine when only read, but wrap it in `useMemo` or hoist it if it feeds a dependency array or a memoized child.)

Flatten nested ternaries into top-to-bottom branches:

```ts
const status = (() => {
  if (a && b) return "BOTH";
  if (a) return "A";
  if (b) return "B";
  return "NONE";
})();
```

A single-level ternary is fine. Mind the logical-operator pitfalls — `&&`/`||` return operands, not booleans:

```tsx
{items.length > 0 && <List />}  // not `items.length &&` → renders 0
const count = value ?? 10;      // ?? guards null/undefined only; || drops all falsy (0, "")
```

Align range checks like a number line so direction is uniform:

```ts
if (minPrice <= price && price <= maxPrice) { /* ... */ }
```

See also: [reducing viewpoint jumps](https://frontend-fundamentals.com/code-quality/en/code/examples/user-policy.html), [simplifying ternaries](https://frontend-fundamentals.com/code-quality/en/code/examples/ternary-operator.html), [left-to-right comparisons](https://frontend-fundamentals.com/code-quality/en/code/examples/comparison-order.html).

## Predictability

> Match a developer's expectation to the code's actual behavior.

### Don't overload names — same name, same behavior

A wrapper named exactly like the library it wraps hides its added behavior. Callers expect a plain GET; they get an authenticated request.

```ts
// Before: `http.get` secretly fetches a token and injects an auth header
// After: name the wrapper and the extra behavior
export const httpService = {
  async getWithAuth(url: string) {
    const token = await fetchToken();
    return httpLibrary.get(url, { headers: { Authorization: `Bearer ${token}` } });
  },
};
```

The deeper rule isn't "avoid name collisions" — it's **the same name must mean the same behavior.** A `get` that also logs, refreshes tokens, or mutates state is unpredictable even under a unique name; collisions just make it worse.

See also: [managing non-overlapping names](https://frontend-fundamentals.com/code-quality/en/code/examples/http.html).

### Unify return types for same-kind functions

Functions of the same kind should return the same shape. If some API Hooks return the Query object and others return `query.data`, every call site must re-check. Pick one convention (e.g. API Hooks always return the Query object).

For validation, an inconsistent return type is a real bug, not just friction — an object is always truthy:

```ts
if (checkIsAgeValid(age)) { /* runs even when invalid if it returns an object */ }
```

Model these as a discriminated union so the type system narrows for you:

```ts
type ValidationResult = { ok: true } | { ok: false; reason: string };

function checkIsAgeValid(age: number): ValidationResult {
  if (!Number.isInteger(age)) return { ok: false, reason: "Age must be an integer." };
  if (age < 18) return { ok: false, reason: "Age must be at least 18." };
  return { ok: true };
}
```

The same shape fits API, form, and async states:

```ts
type AsyncState<T> =
  | { status: "loading" }
  | { status: "success"; data: T }
  | { status: "error"; error: Error };
```

See also: [unifying return types](https://frontend-fundamentals.com/code-quality/en/code/examples/use-user.html).

### Surface hidden logic

A function's name, parameters, and return type should predict everything it does. A `fetchBalance(): Promise<number>` that also logs runs that log everywhere — even where it isn't wanted — and a logging failure can break the fetch. Keep the side effect at the call site:

```tsx
async function fetchBalance(): Promise<number> {
  return http.get<number>("...");
}

<Button
  onClick={async () => {
    const balance = await fetchBalance();
    logging.log("balance_fetched");
    await syncBalance(balance);
  }}
/>;
```

Hidden logic commonly looks like:

- a getter/query that mutates global state or cache
- a selector that sorts the original array in place
- a side effect (API call, routing, storage write) run during render
- an interceptor/middleware that quietly reshapes responses
- a parser/config that silently injects defaults

If a side effect is needed, name it — or better, run it explicitly at the call site.

See also: [revealing hidden logic](https://frontend-fundamentals.com/code-quality/en/code/examples/hidden-logic.html).

## Cohesion

> Things that change together live together — one change, one edit site.

The core risk of low cohesion is the missed sync: two places must change together and only one does.

### Co-locate files that change together

Splitting by file *type* (`components/`, `hooks/`, `utils/`, …) hides what moves together and leaves dead code when a feature is removed. Group by domain/feature instead, so a cross-domain reference shows up in the import path and deleting a feature deletes its directory:

```text
src/
└─ domains/
   ├─ Domain1/   { components, hooks, utils }
   └─ Domain2/   { components, hooks, utils }
```

This is the motivation behind Feature-Sliced Design:

- **Layer:** `app → pages → widgets → features → entities → shared`
- **Slice:** a domain within a layer (`user`, `cart`)
- **Segment:** within a slice (`ui`, `model`, `api`, `lib`)

A slice *is* "files that change together in one directory." Toss asks you to spot bad references by reading import paths; FSD enforces them as rules — higher layers reference lower ones, sibling slices don't reference each other directly.

See also: [co-locating files modified together](https://frontend-fundamentals.com/code-quality/en/code/examples/code-directory.html).

### Eliminate magic numbers (single source of truth)

Same fix as in readability, different motive. If `delay(300)` waits for a 300ms animation, the two must change together — a bare literal lets one drift. A named constant both explains the number and gathers the values that must move as one.

| Lens | What's wrong |
|------|--------------|
| Readability | you don't know what `300` means |
| Cohesion | when `300` changes, the thing it must move with drifts |

Readability is a static-understanding problem; cohesion is a change-time problem.

See also: [eliminating magic numbers](https://frontend-fundamentals.com/code-quality/en/code/examples/magic-number-cohesion.html).

### Form cohesion

A form can be cohesive at the field level or the form level. The question isn't "simple vs complex" — it's **what is the unit of change?**

| Approach | Shape | Strong when |
|----------|-------|-------------|
| Field-level | each field owns its own validation | fields change/reuse independently — async checks (ID availability), shared fields |
| Form-level | one schema validates the whole form (e.g. Zod resolver) | fields are interdependent and move as one — password confirm, totals, multi-step sign-up |

```tsx
const schema = z.object({
  name: z.string().min(1, "Enter your name."),
  email: z.string().min(1, "Enter your email.").email("Enter a valid email."),
});
useForm({ resolver: zodResolver(schema) });
```

Mental model: *does this form change per-field, or as one block?* A common hybrid is to start with a whole-form schema and peel off a field only when it needs async validation or reuse.

See also: [form cohesion](https://frontend-fundamentals.com/code-quality/en/code/examples/form-fields.html).

## Coupling

> Confine the blast radius of a change.

Coupling and cohesion are the same axis from opposite ends: gather what changes together, cut what changes apart.

### Manage one responsibility at a time

A Hook that owns "every query param on the page" couples unrelated params — editing `cardId` logic touches the whole Hook, and every dependent component is in scope. Split by responsibility (see [`useCardIdQueryParam`](#split-functions-merged-by-logic-kind)) to shrink the impact radius.

| Lens | Problem |
|------|---------|
| Readability | one Hook holds too much context to read |
| Coupling | too much depends on one Hook, so one edit breaks distant code |

> Gather → entangle → spread. Unrelated things put in one place start depending on each other, and a change spreads to places it shouldn't.

See also: [managing single responsibilities](https://frontend-fundamentals.com/code-quality/en/code/examples/use-page-state-coupling.html).

### Allow duplication

Same shape doesn't mean shared fate. Hoisting look-alike code into a common Hook raises cohesion but can over-couple: once the shared Hook absorbs per-caller branches, its arg list grows and every edit forces a retest of all callers.

| Kind | Definition | Prescription |
|------|------------|--------------|
| Essential duplication | always changes for the same reason | unify it |
| Accidental duplication | looks alike now, changes for different reasons | keep it duplicated |

Decide by the *reason it changes*, not its shape. DRY and WET aren't opposites — WET (and the Rule of Three) tell you *when* DRY pays off.

See also: [tolerating code duplication](https://frontend-fundamentals.com/code-quality/en/code/examples/use-bottom-sheet.html).

### Remove props drilling

Props drilling is middle components passing values they don't use. The cost shows up on rename/delete: removing a prop means editing every relay, not just the consumer. Climb the ladder only as far as needed:

```text
props → children → Context
```

- **props** — most explicit; leave shallow, meaningful drilling alone.
- **children (composition)** — the parent assembles the child and passes it through, so middle components stop relaying props they don't use.
- **Context** — last resort for trees too deep for composition. It hides the data flow, so reaching for it too early trades coupling for lost predictability.

```tsx
// Composition: parent assembles the leaf; the middle layer never sees items/recommendedItems
<ItemEditBody keyword={keyword} onKeywordChange={setKeyword} onClose={onClose}>
  <ItemEditList items={items} recommendedItems={recommendedItems} onConfirm={onConfirm} />
</ItemEditBody>
```

#### Context vs Zustand vs React Query

| Tool | What it is | Problem it solves |
|------|------------|-------------------|
| Context API | React built-in | a delivery channel for passing values down the tree |
| Zustand | external library | global client-state storage and management |
| React Query | external library | server-state caching and synchronization |

```text
Passing a value down?   props → children → Context
Where should state live? useState → lift state up → Zustand/global store
```

Context is a delivery mechanism, not a full state-management solution by itself — putting frequently-changing values in it re-renders all subscribers. Reach for Zustand when ownership is unclear, distant components share client state, or state must outlive a component. Keep server data in React Query, not Zustand, or caching/sync gets tangled.

See also: [removing props drilling](https://frontend-fundamentals.com/code-quality/en/code/examples/item-edit-modal.html).

## How the Pillars Relate

| Pillar | What it cuts/gathers |
|--------|----------------------|
| Readability | reduce the context one chunk carries |
| Predictability | make name/type/signature trustworthy |
| Cohesion | gather what changes together |
| Coupling | cut what changes apart |

Readability is the base: you can't predict, find cohesive units, or trace coupling in code you can't read. Predictability rests on good names and types. Cohesion and coupling are one axis judged by the unit of change.

The decoupling tools — splitting, allowing duplication, composition, Context, global state — all trade off against predictability or cohesion. So improving coupling is never "cut everything"; it's cutting only the things that truly change apart, only as much as needed.
