# AWS Agent-Automation

> Last updated: 2026-07-26

## TL;DR

How to configure an AWS account so a coding **agent can run DevOps/IaC unattended**
*safely* — the identity it uses, the permission fence it lives inside, and the
guardrails (cost, audit, kill switch) that bound its blast radius.

**Use this when:**

- you want to hand an agent an AWS identity to run Terraform / the CLI on your behalf
- you are deciding how to scope an IAM identity for headless, repeatable infra work
- you are bootstrapping a new project's AWS account from root

**Don't use this for:**

- the application's *runtime* S3 access (upload/download/presign) → `../py/py-aws-s3.md`
- general Python service architecture → `../py/py-backend-architecture.md`

> **Status: complete.** All architecture decisions are settled and recorded in
> [Appendix A: Architecture Decision Records](#appendix-a-architecture-decision-records)
> (ADR-001…013); the general-guide body and the [Worked Example](#worked-example)
> bootstrap are written.

> **Production-posture scope:** the worked example and ADR ledger below instantiate a
> **maximally conservative** production posture: human-only, MFA-gated production
> access. That is a safe reference implementation, not a universal maturity law — and
> it is deliberately **stricter than** the Factory OS
> [`orbit-3 maturity × change-risk gradient`](../factory-os/orbit-engineering.md#autonomy--the-orbit-gradient)
> asks even at its mature/high-stakes rung, where a short-lived CI identity keeps
> executing repeatable deploys and what moves to the human is *authority* (the GCP
> guide instantiates that shape). Under the same gradient, a project may explicitly
> authorize keyless CI/agent production deployment while it is a pre-user,
> low-blast-radius MVP. Any project re-cutting the production identity mapping must do
> so coherently — normally to a repository/ref-scoped production OIDC role — rather
> than selectively copying the human-only policies below. Human bootstrap, least
> privilege, audit, rollback/backup, budget controls, and a human kill switch remain
> mandatory at every posture.

## Table of Contents

| Phase | Section |
|-------|---------|
| 0. Concepts | [Core Model](#core-model), [Parameters](#parameters), [Identity Inventory](#identity-inventory) |
| 1. Bootstrap | [Account Foundation](#account-foundation), [Human Bootstrap](#human-bootstrap) |
| 2. Identity | [Agent Identity](#agent-identity) |
| 3. The Fence | [Authorization Fence](#authorization-fence) |
| 4. Operate | [IaC Participation](#iac-participation), [Guardrails & Safety Net](#guardrails--safety-net) |
| 5. Apply | [Worked Example](#worked-example) |
| Appendix | [A: Architecture Decision Records](#appendix-a-architecture-decision-records), [B: OIDC for Keyless CI](#appendix-b-oidc-for-keyless-ci-authentication), [C: Permissions Boundaries](#appendix-c-permissions-boundaries), [Decision Backlog](#decision-backlog) |

## Core Model

Two mental splits anchor everything in this doc:

- **Two identities.** The *operator/DevOps identity* runs Terraform and provisions
  infra. The *runtime identity* is what the deployed app uses (e.g. S3
  put/get/presign). They are different identities with different fences; the
  runtime identity is created *by* the IaC the operator identity runs.
- **Bootstrap (once, human) vs steady-state (repeatable, agent).** A human must
  seed the agent's identity and grant it a fenced policy — an agent cannot create
  its own identity or grant itself power. After that seam, the agent operates
  unattended *inside* the fence.

Authn vs authz vs identity, in one line: a **credential** proves *which identity*
you are (authentication); a **policy** attached to that identity decides *what it
may do* (authorization). "admin" / "agent" are not user *types* — they are just
IAM users with different policies attached.

The full identity set this model produces is enumerated in
[Identity Inventory](#identity-inventory).

## Parameters

The body uses placeholders; instantiate per project. Identity and resource names
**derive from `<project>`**, so nothing bakes in a one-off project name. Example
values:

| Placeholder | Meaning | Convention | Example |
|---|---|---|---|
| `<region>` | the single allowed region | — | `ap-northeast-2` |
| `<project>` | name prefix everything is fenced to | — | `myapp` |
| `<agent-user>` | per-project DevOps IAM user (`local`) | `<project>-agent` | `myapp-agent` |
| `<dev-deployer-role>` | GitHub Actions OIDC role for `dev` | `<project>-dev-deployer` | `myapp-dev-deployer` |
| `<prod-deployer-role>` | human MFA-assumed role for `prod` | `<project>-prod-deployer` | `myapp-prod-deployer` |
| `<runtime-role>` | per-env app runtime role (IaC-created) | `<project>-<env>-runtime` | `myapp-dev-runtime` |

## Identity Inventory

Every identity the model produces, and crucially **who creates it**. Only the two
**bootstrap** identities are made by a human; the rest are created by the IaC the
agent (or a bootstrap stack) runs.

| Identity | Type | Used by | Scope | Created by | Credential |
|---|---|---|---|---|---|
| root | account owner | nobody (locked) | unrestricted | sign-up | email + password + MFA — break-glass |
| admin user | IAM user | the human operator | `AdministratorAccess` | **human (bootstrap)** | console + MFA, no keys — break-glass |
| `<agent-user>` | IAM user | the agent | `local` only | **human (bootstrap)** | long-lived access keys (on the machine) |
| `<dev-deployer-role>` | OIDC IAM role | GitHub Actions | `dev` | IaC † | short-lived via OIDC; nothing stored |
| `<prod-deployer-role>` | IAM role | the human (assume + MFA) | `prod` | IaC † | short-lived via assume-role + MFA |
| `<runtime-role>` (per env) | IAM role | the deployed app | that env's app permissions (e.g. S3 put/get/presign under `<project>-<env>-*`) | IaC † | **temporary creds auto-delivered to the compute** |

† *Which* IaC stack/runner creates the cross-environment and IAM resources — and
whether the `local` agent itself may create IAM roles at all — is the subject of
**D5** (IAM self-management + permissions boundary), still pending.

### Persistent role vs temporary credentials

A common confusion: *"the agent makes a temporary runtime identity."* Separate the
two:

- The **runtime identity is a *persistent* IAM role**, created once by Terraform —
  a normal resource that exists until Terraform destroys it.
- The **credentials are temporary.** When the deployed app runs on AWS compute
  (EC2 instance profile / ECS task role / Lambda execution role) with that role
  attached, AWS hands the app **short-lived credentials that auto-rotate** —
  nothing is stored in the app.

So the agent's Terraform *provisions* a standing runtime role (identity B); the
running app *receives* rotating temporary credentials from it. **The identity is
durable; only the credential is ephemeral.** (`local` usually skips this — the app
just uses the developer's local credentials, or `local_file` mode with no AWS.)

### The bootstrap seam

A human creates exactly the two **bootstrap** identities (admin user,
`<agent-user>`); every other identity is created by IaC. An agent cannot create
its own identity or grant itself power — that is the one thing that must be seeded
by hand.

## Account Foundation

Account-wide settings, established once, that everything else sits on — none tied
to a specific identity or environment.

| Setting | Decision | Source |
|---|---|---|
| Account model | **One AWS account** for the project (a verified-empty sandbox); Organizations / SCPs deferred | ADR-001 |
| Region | all resources in a **single region** `<region>`, enforced by the region-lock Deny in the fence and boundary | ADR-005 / ADR-007 |
| Root user | **MFA on, then locked away** — break-glass only; never used for daily work, never given to the agent | ADR-002 |
| Cost guardrail | an **AWS Budget** at a monthly threshold, email alerts at 80% / 100% | ADR-010 |
| Audit | a **CloudTrail trail → S3** (management events) — the durable record of every API call | ADR-011 |
| Tagging | `Project` / `Environment` / `ManagedBy` on every resource via Terraform `default_tags` | ADR-012 |

These are the account's safety floor: the region lock bounds *where*, the budget
bounds *cost*, CloudTrail bounds *accountability*, and root-lockdown removes the one
identity no fence can constrain.

## Human Bootstrap

The **bootstrap seam**: an agent cannot create its own identity or grant itself
power, so a human performs these one-time steps *before* the agent can run.
Everything past this seam is created by the IaC the agent runs.

A human (signed in appropriately) sets up, in order:

1. **Secure root** — enable virtual MFA on the root user; confirm the root *email*
   account also has MFA (it is the account-recovery back door). Then stop using
   root. (ADR-002)
2. **Admin identity** — create a personal **admin IAM user**, attach
   `AdministratorAccess`, enable MFA, use it **console-only (no access keys)**.
   Administer via this user from now on, not root. (ADR-002)
3. **Permissions boundary** — create the `<project>-boundary` managed policy (the
   project's hard ceiling: region + `<project>-*` + escalation/audit deny). It is
   **human-owned**; the agent must never edit it. (ADR-006 / ADR-007)
4. **Agent identity** — create the `<project>-agent` IAM user, attach its
   `local`-scoped policy, and generate **access keys**; store them in a named
   profile (`~/.aws/credentials`), never in git. (ADR-002 / ADR-005)
5. **CI + prod identities** — register the **GitHub OIDC provider** and create the
   `<dev-deployer-role>` (trust scoped to the repo/deploy-branch) and the
   `<prod-deployer-role>` (human-assumable, MFA required). These grant dev/prod
   access, so the **human/admin** owns their creation — not the `local` agent.
   (ADR-003 / ADR-004 / Appendix B)
6. **State backend** — create the per-env Terraform **state buckets**
   (`<project>-<env>-tfstate`, encryption + versioning) out of band — the
   chicken-and-egg: state can't hold the bucket that holds state. (ADR-008)
7. **Secrets** — set secret values (e.g. the LLM API key) in **SSM Parameter
   Store** (SecureString), out of band. (ADR-013)

After this, the agent — using its `local` keys — runs Terraform to create
everything else (local buckets, the local runtime role, …) under the boundary.
`dev`/`prod` runtime roles are created by their own env's deploy (CI / human).

## Agent Identity

Per-environment identity & credentials (ADR-003): `local` → the `<agent-user>` IAM
user's long-lived keys (on the operator's machine); `dev` → a GitHub Actions OIDC
role (no stored keys); `prod` → a human-only MFA assume-role. The agent's own
permissions are the `local` fence in [Authorization Fence](#authorization-fence);
the full identity set is in [Identity Inventory](#identity-inventory).

## Authorization Fence

The agent operates inside **two policy surfaces** (ADR-005, ADR-006, ADR-007):

- **① the agent's identity policy** — caps the agent itself.
- **② the `<project>-boundary`** — caps every role the agent creates.

Both are **tight allowlists** (the primary control), plus a **minimal explicit
Deny** kept only as insurance against this design's risks: region drift,
allow-broadening, and autonomous IAM creation (ADR-007). Everything else is
implicitly denied by the allowlist.

### ① Agent identity policy (attached to `<agent-user>`)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    { "Sid": "AllowLocalS3", "Effect": "Allow", "Action": "s3:*",
      "Resource": ["arn:aws:s3:::<project>-local-*", "arn:aws:s3:::<project>-local-*/*"] },

    { "Sid": "CreateOnlyBoundedRoles", "Effect": "Allow",
      "Action": ["iam:CreateRole", "iam:AttachRolePolicy", "iam:PutRolePolicy", "iam:TagRole"],
      "Resource": "arn:aws:iam::<account-id>:role/<project>-*",
      "Condition": { "StringEquals": {
        "iam:PermissionsBoundary": "arn:aws:iam::<account-id>:policy/<project>-boundary" } } },

    { "Sid": "RegionLock", "Effect": "Deny",
      "NotAction": ["iam:*", "sts:*", "cloudfront:*", "route53:*"], "Resource": "*",
      "Condition": { "StringNotEquals": { "aws:RequestedRegion": "<region>" } } },

    { "Sid": "EnvDeny", "Effect": "Deny", "Action": "s3:*",
      "Resource": ["arn:aws:s3:::<project>-dev-*", "arn:aws:s3:::<project>-dev-*/*",
                   "arn:aws:s3:::<project>-prod-*", "arn:aws:s3:::<project>-prod-*/*"] }
  ]
}
```

- `AllowLocalS3` / `CreateOnlyBoundedRoles` — the allowlist: local S3 + creating
  `<project>-*` roles *only if* the boundary is attached.
- `RegionLock` / `EnvDeny` — the kept backstop.
- No explicit escalation deny here: `iam:CreateUser` / `CreateAccessKey` / boundary
  edits simply aren't in the allowlist, so they're already implicitly denied.

### ② `<project>-boundary` (attached to every role the agent creates)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    { "Sid": "CeilingAllow", "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:ListBucket"],
      "Resource": ["arn:aws:s3:::<project>-*", "arn:aws:s3:::<project>-*/*"] },

    { "Sid": "RegionLock", "Effect": "Deny",
      "NotAction": ["iam:*", "sts:*", "cloudfront:*", "route53:*"], "Resource": "*",
      "Condition": { "StringNotEquals": { "aws:RequestedRegion": "<region>" } } },

    { "Sid": "NoEscalation", "Effect": "Deny",
      "Action": ["iam:CreateUser", "iam:CreateAccessKey", "iam:*PermissionsBoundary",
                 "iam:CreateRole", "iam:AttachRolePolicy"],
      "Resource": "*" }
  ]
}
```

- `CeilingAllow` — the maximum a created role may do (runtime S3 on `<project>-*`);
  a role's own policy is capped to this by intersection.
- `NoEscalation` — the one load-bearing explicit Deny: no created role can create
  users/keys/roles or alter a boundary, regardless of what policy it carries.

**The decisive contrast:** the agent *can* create (bounded) roles; the roles it
creates *cannot* create roles — the privilege chain stops one level down.

## IaC Participation

**Tool:** Terraform. **State:** remote in S3 for *every* environment, one bucket
per env, with S3-native locking — never DynamoDB, never git (ADR-008).

| Env | State bucket | Accessed by | Lock |
|---|---|---|---|
| local | `<project>-local-tfstate` | `<agent-user>` | S3-native (`use_lockfile`) |
| dev | `<project>-dev-tfstate` | `<dev-deployer-role>` | S3-native |
| prod | `<project>-prod-tfstate` | `<prod-deployer-role>` | S3-native |

- State is shared via the S3 backend, **never via git** — it can hold secrets in
  plaintext and is machine-managed (`*.tfstate`, `.terraform/` are gitignored).
- **Bootstrap (chicken-and-egg):** the state buckets cannot live in the state they
  back; create them once out of band (hand-create, or local-state-then-migrate).

**Autonomy gates (ADR-009):**

| Env | Agent autonomy |
|---|---|
| local | **full** — `plan`→`apply` and `destroy` freely within the fence; no human gate |
| dev | human **merge-gate** — agent opens PRs; a human merge triggers the CI deploy (ADR-003) |
| prod | **human-only** — agent has zero access (ADR-004) |

Gate by *environment*, not by action: the fence is the guard in throwaway `local`;
human gates apply only where mistakes have real consequences.

## Guardrails & Safety Net

- **Cost (ADR-010):** an AWS Budget of **$20/mo**, email at 80% / 100% — the
  early-warning for runaway autonomous spend.
- **Audit (ADR-011):** a **CloudTrail trail → S3** (management events) records every
  API call, so autonomous actions are auditable with durable retention.
- **Kill switch (ADR-011):** a human **deactivates the agent's access key** to stop
  it instantly (auth-layer cutoff — every call stops, infra untouched, reversible).
  **Console-only by design:** the admin is console-only (ADR-002) and the agent
  cannot deactivate itself, so the documented procedure is
  *Console → IAM → Users → `<agent-user>` → Security credentials → Deactivate*
  (CloudShell is the only console-session CLI alternative).
- **Failure (ADR-011):** on `apply` failure the agent **halts and surfaces** — no
  blind retry; a deliberate next run or a human converges.
- **Drift (ADR-011):** detection is automatic on every `plan` (refresh + diff);
  `apply` resolves it config-wins. `local` auto-converges; `dev`/`prod` drift
  surfaces in the gated plan for human review; frequent drift is a process smell to
  investigate, not to auto-paper-over.

## Worked Example

A concrete bootstrap using the [Parameters](#parameters)
(`<project>` = `myapp`, `<region>` = `ap-northeast-2`). Do the **human**
steps once, then hand the agent its keys.

### A. Account foundation (human, console)

1. **Root MFA** — Console → IAM → add a virtual MFA to the root user; confirm the
   signup email has MFA; stop using root.
2. **Budget** — Console → Billing → Budgets → create a monthly **$20** budget,
   alerts at 80% / 100% to your email.
3. **CloudTrail** — Console → CloudTrail → create a trail (management events) →
   deliver to a new bucket `myapp-cloudtrail`.

### B. Identities (human, console)

4. **Admin user** — IAM → Users → create `you-admin` → attach `AdministratorAccess`
   → enable console + MFA → **no access keys**. Sign in as this user from now on.
5. **Permissions boundary** — IAM → Policies → create `myapp-boundary`
   from the boundary JSON in [Authorization Fence ②](#authorization-fence).
6. **Agent user** — IAM → Users → create `myapp-agent` → attach an inline
   policy = the agent JSON in [Authorization Fence ①](#authorization-fence) →
   **create access key** → `aws configure --profile myapp-agent`.
7. **CI + prod roles** — create the GitHub OIDC provider + `myapp-dev-deployer`
   (trust = your repo / deploy branch; see [Appendix B](#appendix-b-oidc-for-keyless-ci-authentication))
   and `myapp-prod-deployer` (trust = `you-admin`, condition
   `aws:MultiFactorAuthPresent = true`).

### C. State backend + secrets (human, once)

8. Create `myapp-local-tfstate`, `myapp-dev-tfstate`,
   `myapp-prod-tfstate` (encryption + versioning). Configure the
   Terraform S3 backend with `use_lockfile = true` (no DynamoDB).
9. SSM → Parameter Store → create SecureString params under
   `/myapp/<env>/…` (e.g. the LLM API key). Never in Terraform/git.

### D. Hand off to the agent

10. `aws sts get-caller-identity --profile myapp-agent` — confirm the
    identity.
11. Sanity-check the fence: an action outside `myapp-local-*` or outside
    `ap-northeast-2` should be **denied** (a good sign).
12. The agent now runs Terraform on `local` (plan → apply) within its fence; `dev`
    deploys via merge → GitHub Actions; `prod` stays human-only.

### Kill switch (emergency)

Console → IAM → Users → `myapp-agent` → Security credentials →
**Deactivate** the access key. Stops the agent instantly; infra untouched;
reversible (ADR-011).

---

## Appendix A: Architecture Decision Records

**ADR conventions (granularity rule):** a *full* ADR (Context / Decision /
Consequences) is reserved for load-bearing decisions whose "why" stays valuable.
Small, obvious, or already-satisfied sub-decisions are captured as terse bullets
inside the relevant ADR, not as their own record.

### ADR-001: AWS Account Model

- **Status:** Accepted (2026-06-26)
- **Context:** Goal — make the project safely *agent-automatable*: an agent runs
  AWS/DevOps unattended via an IAM identity we provide. The operator is a solo
  developer working under a near-term deadline. The existing AWS account was
  verified essentially **empty**. Two isolation boundaries were weighed:
  - *IAM-policy fence within a single account* — a **soft** wall; safety depends
    on the policy being correct. One policy bug can cross projects.
  - *Account boundary via an Organizations member account* — a **hard** wall;
    holds even with a wide-open policy. Also unlocks **SCPs** (a permission
    ceiling above IAM that even a compromised in-account admin/agent cannot
    override). But SCPs require Organizations + member accounts.
- **Decision:** **Single account + per-project IAM user + scoped policy.** Defer
  Organizations.
- **Rationale:** The account is empty, so the main payoff of a dedicated account
  (isolating *other* valuable resources) is moot — the whole account already is
  the project sandbox. Organizations adds cognitive load (account
  switching, cross-account roles) that risks more new mistakes than the SCP
  guardrail prevents at P0. The remaining safety net (IAM fence + region lock +
  budget alarm + kill switch) is sufficient for an empty, single-project account.
- **Consequences:**
  - Give up SCP (the account-level, unbreakable second wall) for now.
  - Isolation between any *future* projects in this account relies on policy
    correctness until the upgrade is taken.
  - **Upgrade path:** when projects multiply or stakes rise, this account becomes
    the Organizations *management* account and new work moves into member
    accounts with SCPs. Low-cost migration.
- **General-doc rule derived:** *Default = a dedicated member account per
  project. Exception = a single account when it is a verified-empty sandbox
  dedicated to one project* (this project qualifies).

### ADR-002: Human Admin & Root Identity

- **Status:** Accepted (2026-06-26)
- **Context:** Only the root user exists today. Root is unrestricted (cannot be
  limited by policy) and is the account's master key. Best practice is to stop
  using root for daily work and operate via a non-root admin identity. Open
  sub-points: MFA method, how admin permissions are granted, whether the admin
  holds CLI keys, and root-email recovery hygiene.
- **Decision:**
  - **Root:** enable **virtual MFA** (authenticator app), then lock away —
    break-glass only.
  - Create a **personal admin IAM user**; attach the AWS-managed
    `AdministratorAccess` policy **directly** (no group — single operator).
  - Admin user is **console-only (no access keys)**; long-lived automation keys
    belong only to the fenced agent user.
  - Root **email account** already has its own MFA — the recovery back-door is
    closed (verified; no separate ADR needed).
- **Rationale:**
  - Virtual MFA is free and sufficient for P0; a hardware security key is
    deferred.
  - Direct attach: with one admin, a group adds a layer with no benefit. A group
    (or IAM Identity Center) is the scale-up habit and is the documented general
    default.
  - Console-only admin keeps the most powerful policy off the CLI/credential-file
    attack surface: a leaked admin key is catastrophic, a leaked *agent* key is
    fenced.
  - "admin" is not a special user type — it is just an IAM user with
    `AdministratorAccess` attached. Identity (authn) and permissions (authz) are
    separate.
- **Consequences:**
  - If CLI admin actions are later needed (e.g. a bootstrap Terraform stack),
    issue **temporary credentials** rather than minting long-lived admin keys.
  - Adding more humans later → migrate to an `Admins` group, or to IAM Identity
    Center (the modern default for human sign-in).

### ADR-003: Environment Model & Per-Environment Identity Mapping

- **Status:** Accepted (2026-06-26)
- **Context:** The project's PRD defines `local` and `dev` environments (separate buckets,
  separate Terraform state). The agent-automation goal requires deciding which
  environments the agent may touch and how its identity maps across them. The
  operator set governance constraints: **prod is human-only** (the agent gets
  zero prod permissions); the agent's reach is **local + dev**; **dev is deployed
  via GitHub Actions (CI)**. Industry norm: human devs use one identity assuming
  per-account roles via SSO, with environments separated by account and prod
  isolated; automation/CI uses per-environment short-lived OIDC roles, especially
  isolating prod. A headless agent is closer to CI than to a human dev.
- **Decision:**
  - **Environments:** `local`, `dev`, `prod` — `prod` governed as **human-only**.
  - **Identity mapping:**
    - `local` → the agent's IAM user (`<agent-user>`) **long-lived keys**, used
      directly on the operator's machine.
    - `dev` → deployed by **GitHub Actions via an OIDC role**
      (`<project>-dev-deployer`); **no long-lived keys stored**. The agent
      influences dev only *indirectly* by pushing code — it never holds dev's AWS
      credentials.
    - `prod` → **human-only** identity; the agent's fence **hard-denies** all prod
      resources.
  - **dev deploy gate:** the agent opens branches/PRs; **a human merges** to the
    deploy branch to trigger the dev deployment. The human is the final gate.
  - **Enforcement:** resource naming `<project>-<env>-*`; the agent's policy
    allows `local` and denies `dev`/`prod`; the OIDC role is scoped to `dev`;
    `prod` is reachable only by the human identity.
- **Rationale:**
  - Shrinks the long-lived key's blast radius to the **throwaway `local`** env —
    the most dangerous credential touches the least important environment.
  - dev uses **short-lived CI credentials (OIDC)** — nothing stored to leak.
  - prod stays entirely outside the agent; a human merge keeps dev changes
    human-reviewed.
  - Matches industry norms: automation uses per-env short-lived roles; prod is
    isolated; one actor = one identity (the agent is one identity scoped to
    `local`; CI is a separate identity).
- **Consequences:**
  - **Pulls GitHub Actions + OIDC into scope.** The project's PRD lists "GitHub Actions
    deployment" as out of scope. This requires a GitHub OIDC identity provider in
    AWS + a `dev-deployer` role whose trust policy is scoped to the repo/branch,
    plus a CI workflow. **The project's PRD must be updated.**
  - **In a single account, prod is only *policy*-separated from the agent (soft
    wall).** When prod is actually stood up, strongly consider giving prod its own
    account (the Organizations upgrade from ADR-001). **"prod stand-up" is a
    concrete upgrade trigger.**
  - Two AWS-reaching automation identities to manage: the agent's `local` IAM
    user and the `dev-deployer` OIDC role. The prod identity is human.
- **Reference-posture rule derived:** *Long-lived agent keys touch only
  throwaway/local environments. Shared/dev environments deploy via CI short-lived
  (OIDC) roles. In this conservative posture, prod is human-only; account-level isolation
  is the recommended escalation but may be deferred while single-account policy
  separation is accepted (see ADR-004).*

### ADR-004: Production Human Identity & Single-Account Decision

- **Status:** Accepted (2026-06-26)
- **Context:** ADR-003 set prod as human-only with the agent hard-denied, and
  flagged "prod stand-up" as a trigger to adopt Organizations. The operator has
  **declined that trigger**: prod stays in the **single account** even once real.
  So prod↔agent (and prod↔non-prod) separation remains **policy-based (a soft
  wall)** — accepted. Remaining question: which *human* identity manages prod?
  Using the admin user (`AdministratorAccess`) for prod deploys violates least
  privilege (unbounded fat-finger blast radius, overexposes the crown-jewel
  identity, no separation of duties). A standing prod IAM user with long-lived
  keys makes prod credentials the highest-value leak target.
- **Decision:**
  - prod stays in the **single account** (no Organizations); policy-based
    separation from the agent is accepted.
  - prod is managed by a human via a **`prod-deployer` IAM role**, scoped to prod
    resources, **assumed with MFA required** ("sudo for prod"). Short-lived
    credentials only — **no standing prod keys**.
  - The **admin user is not used for routine prod work** (break-glass only); the
    agent has **zero** prod access (ADR-003).
- **Rationale:**
  - prod is the most sensitive env → avoid standing long-lived prod credentials;
    require an explicit, MFA-gated elevation step.
  - A prod-scoped role bounds blast radius versus god-mode admin.
  - Works in a single account; Organizations not required.
- **Consequences:**
  - Setup: a `prod-deployer` role whose trust policy allows the human principal to
    assume it only with `aws:MultiFactorAuthPresent = true`; a `~/.aws/config`
    profile with `role_arn` + `mfa_serial`; prod-scoped permissions on the role.
  - prod↔agent / prod↔non-prod separation is **policy-based (soft)** in one
    account — residual risk accepted; revisit Organizations if stakes rise.
  - The base identity that assumes the role is, pragmatically, the existing admin
    user with the discipline "prod work goes *only* through `prod-deployer`"; a
    purist setup would assume from a lower-privilege personal user.
- **Reference-posture rule derived:** *In this conservative posture, prod is human-only
  and reached via an MFA-gated, prod-scoped assume-role ("sudo for prod") — never
  via the admin identity or standing prod keys. Separate-account isolation is the
  recommended escalation when single-account policy separation becomes insufficient.*

### ADR-005: The Agent's `local` Authorization Fence

- **Status:** Accepted (2026-06-27)
- **Context:** The agent (`<agent-user>`) is scoped to `local` (ADR-003). Its IAM
  policy must let it run Terraform for local infra and **nothing else**. Two
  postures for the Allow side: an enumerated service allowlist + an overriding
  Deny guardrail, vs a broad `Allow *` relying on Deny to claw permissions back.
- **Decision:**
  - **Allow posture:** an enumerated **service allowlist** (P0 = **S3** for the
    local buckets), grown per service as PRDs require — **never `Allow *`**.
  - **Scoping dials:**
    - **Region lock** — Deny any action where `aws:RequestedRegion != <region>`.
      (Global services — IAM/STS — are not region-scoped; they are fenced by
      prefix/service rules and by D5/D6.)
    - **Name-prefix** — Allow S3 only on `arn:aws:s3:::<project>-local-*` and
      `.../*`.
    - **Env deny** — explicit Deny on `<project>-dev-*` and `<project>-prod-*`
      (belt-and-suspenders with ADR-003).
  - **Net effect:** the local agent fully manages `<project>-local-*` S3 in
    `<region>`, and nothing else.
- **Rationale:**
  - Allowlist + Deny is defense-in-depth: a missing Deny still cannot grant a
    service that was never allowed. `Allow *` inverts this — one Deny gap = god
    mode.
  - Explicit Deny always wins in IAM evaluation, so the dials are a hard ceiling
    regardless of what Allow grants.
  - Prefix + region + env-deny bound the blast radius to exactly `local`'s
    resources in one region.
- **Consequences:**
  - Adding a new AWS service for local work requires a deliberate allowlist edit —
    a feature, not a bug (scope stays visible).
  - A few account-level S3 actions (e.g. `s3:ListAllMyBuckets`) cannot be
    ARN-scoped; grant them narrowly and knowingly only if Terraform needs them.
  - Whether the agent may **create IAM resources** for local (e.g. a local runtime
    role) is **out of scope here** — see D5 (IAM self-management + permissions
    boundary).
- **General-doc rule derived:** *Fence an agent with an enumerated service
  allowlist plus an overriding Deny guardrail (region lock + resource name-prefix
  + cross-scope deny) — never `Allow *`. Grow the allowlist deliberately, per need.*

### ADR-006: Agent IAM Self-Management via a Mandatory Permissions Boundary

- **Status:** Accepted (2026-06-27)
- **Context:** The agent's Terraform must create IAM roles (`<runtime-role>`, and
  potentially the dev/prod deployer roles + the OIDC provider — all IAM roles).
  Granting an agent `iam:CreateRole` / `iam:AttachRolePolicy` is the classic
  **privilege-escalation surface**: an agent that can create a role and attach a
  policy could mint an `AdministratorAccess` role and assume it, escaping its own
  fence. Options: (a) agent creates IAM but every created principal must carry a
  permissions boundary; (b) human/bootstrap owns all IAM, agent gets zero `iam:`;
  (c) scoped `iam:` by name-prefix only, no boundary.
- **Decision:** **(a).** The agent may create/manage IAM roles named `<project>-*`,
  but:
  - its own policy **requires** that any role it creates carries the project
    **permissions boundary** — enforced with an `iam:PermissionsBoundary`
    condition on `iam:CreateRole` / `PutRolePolicy` / `AttachRolePolicy`;
  - it **cannot** create/modify/delete the boundary policy itself, create IAM
    users or access keys, or attach admin policies outside the boundary.
- **Mechanism — permissions boundary:** an IAM managed policy attached to a
  principal that **caps** its effective permissions: *effective = (identity
  policies) ∩ (boundary)*. It is like an SCP but at the **individual-identity**
  level and works in a **single account** (no Organizations). By conditioning the
  agent's `iam:Create*` on "the boundary must be attached," the agent physically
  cannot create an unbounded (e.g. admin) role — everything it creates is also
  capped by the boundary.
- **Rationale:** This is AWS's purpose-built containment for *delegated IAM
  creation*. It preserves agent autonomy (the agent provisions runtime/CI role
  infra itself) while making privilege escalation structurally impossible. (b)
  kills autonomy; (c)'s name-prefix alone does not stop an admin-policy attach.
- **Consequences:**
  - A **boundary policy** (`<project>-boundary`) must exist *before* the agent
    runs — **human/bootstrap-owned** (the agent must not own it).
  - The boundary is the project's hard ceiling (region `<region>`, `<project>-*`
    resources, no escalation/billing/org/audit-disable) — its content **overlaps
    D6** (the hard-deny set); D6 defines it.
  - The agent's policy needs the `iam:PermissionsBoundary` conditions plus explicit
    denies on boundary mutation, user/key creation, and out-of-boundary admin.
  - Every role the agent creates inherits the ceiling — even a buggy or compromised
    agent cannot exceed it.
- **General-doc rule derived:** *If an agent must create IAM, require a permissions
  boundary on everything it creates (via an `iam:PermissionsBoundary` condition),
  and forbid it from touching the boundary, creating users/keys, or attaching
  out-of-boundary admin. The boundary is human-owned and is the project's hard
  ceiling.*

### ADR-007: Minimal Explicit-Deny Posture (Allowlist-First)

- **Status:** Accepted (2026-06-27)
- **Context:** ADR-005 chose "allowlist + overriding Deny." The question arose
  whether an extensive explicit deny list (escalation, org, billing, audit) is
  actually necessary. IAM is **deny-by-default**: a tight allowlist already
  implicitly denies everything not granted. In single-account setups without
  Organizations, deny-heavy guardrails (the SCP world) are commonly skipped by
  small teams — tight allowlists do the work. Explicit Deny earns its place only
  as a backstop that (a) survives a future allow-broadening edit, or (b) carves
  danger out of a necessarily-broad grant.
- **Decision:** **Allowlist-first, minimal explicit Deny.** Tight per-surface
  allowlists are the primary control. Explicit Deny is kept only as cheap
  insurance, in three spots:
  1. **Region lock** — a blanket `aws:RequestedRegion != <region>` Deny on both the
     agent policy and the boundary (cross-cutting; cleaner than per-allow
     conditions; near-universal practice).
  2. **Env deny** on the agent policy — explicit Deny on `<project>-dev-*` /
     `<project>-prod-*` (ADR-005), insuring against an accidental broadening of
     the `local`-scoped allow.
  3. **Escalation deny on the `<project>-boundary`** — `iam:CreateUser`,
     `iam:CreateAccessKey`, `iam:*PermissionsBoundary`, `iam:CreateRole`,
     `iam:AttachRolePolicy` — the one load-bearing backstop, because the agent
     creates roles autonomously and we do not hand-author every created role's
     policy.
- **Not added** (rely on implicit deny via tight allowlists): escalation deny on
  the agent's *own* policy, audit-disable deny, org/account/billing deny. Add
  later as defense-in-depth if stakes rise — or via SCPs after an Organizations
  upgrade.
- **Rationale:** Matches real single-account practice (the allowlist does the
  work); avoids cargo-culting a deny list the allowlist already covers; keeps
  exactly the denies that are cheap insurance against this architecture's specific
  risks — cross-region drift, allow-broadening, and autonomous IAM creation.
- **Consequences:**
  - The deny set is small and auditable.
  - If an allowlist is later broadened, the kept denies (region/env/escalation)
    still hold; broadening into audit/org/billing would *not* be caught — accepted
    (add SCPs/denies then).
  - The boundary stays a tight-ish allowlist; expanding what runtime roles may do
    is a deliberate boundary edit.
- **General-doc rule derived:** *Make tight allowlists the primary control; add
  explicit Deny only as cheap insurance against the architecture's specific risks
  (region drift, allow-broadening, autonomous IAM creation) — not as an attempt to
  enumerate all bad actions. Deny-heavy guardrails belong to the SCP/Organizations
  layer.*

### ADR-008: IaC Tool & Terraform State Strategy

- **Status:** Accepted (2026-06-27)
- **Context:** The project's PRD chose Terraform with **local** state per env — assuming no
  CI. ADR-003 introduced dev-via-GitHub-Actions, which breaks local state
  (ephemeral runners; concurrent runs corrupt state). State must therefore live
  somewhere shared, durable, and lockable. It must **never** go in git (it holds
  secrets in plaintext and is machine-managed). Locking options: the classic
  S3 + DynamoDB, or the newer S3-native lockfile — GA since Terraform 1.10
  (2024-11), with DynamoDB-based locking **deprecated** in 1.11.
- **Decision:**
  - **Tool:** Terraform (the project's PRD).
  - **State:** **remote in S3 for *all* environments** (local, dev, prod), **one
    state bucket per env** (`<project>-<env>-tfstate`) so each env's state is
    reachable only by that env's identity.
  - **Locking:** **S3-native `use_lockfile`** — no DynamoDB (the deprecated path).
  - **Never git:** `*.tfstate` / `.terraform/` gitignored; sharing happens via the
    S3 backend, never via git.
  - **Bootstrap:** the state buckets cannot live in the state they back → create
    them once out of band (hand-create, or local-state-then-migrate).
- **Rationale:**
  - CI (dev) requires shared, durable, lockable state → remote S3 + lock.
  - **All-remote (incl. local)** chosen for consistency + durability + sidestepping
    the git/confidentiality problem; the cost (local needs AWS/network) is
    acceptable since local-S3 mode already uses AWS.
  - S3-native locking is GA, simpler (one fewer resource), and the official forward
    path; DynamoDB locking is deprecated.
  - Per-env state buckets align state access with the per-env identity fences.
- **Consequences:**
  - **Project PRD update:** state moves from "local file per env" → "remote S3 per env,
    S3-native lock."
  - `local` now depends on AWS/network for Terraform (no fully-offline local).
  - A one-time state-backend bootstrap step is required (chicken-and-egg).
  - The agent's fence must allow its `<project>-local-tfstate` bucket.
- **General-doc rule derived:** *Store Terraform state in a remote backend (S3),
  never in git. Use S3-native locking on current Terraform (DynamoDB locking is
  deprecated). Give each environment its own state bucket aligned to that
  environment's identity. Bootstrap the state backend once, out of band.*

### ADR-009: Autonomy Gates

- **Status:** Accepted (2026-06-27)
- **Context:** How much may the agent do unattended, per environment? prod is
  human-only (ADR-004); dev is human-merge-gated (ADR-003); `local` is the only
  environment the agent acts on directly, and it is a throwaway sandbox already
  capped by the agent's fence (ADR-005 / ADR-007).
- **Decision:**
  - **local: full autonomy** — the agent runs `plan` → `apply` and `destroy`
    freely within its fence; no human gate.
  - **dev: human merge-gate** (ADR-003) — the agent opens PRs; a human merge
    triggers the CI deploy.
  - **prod: human-only** (ADR-004) — the agent has zero access.
  - The agent still `plan`s before `apply` (logs/observability), but needs no human
    approval on `local`.
- **Rationale:** `local` is disposable and fence-capped, so human gates there add
  latency without safety. The gates that matter (dev merge, prod human-only) are
  already on the environments where mistakes have real consequences.
- **Consequences:**
  - The agent iterates fast on `local` without human round-trips.
  - Irreversibility risk on `local` destroy is accepted (throwaway env).
  - Observability/recovery for autonomous `local` actions is covered by D10 (audit
    + kill switch).
- **Reference-posture rule derived:** *For this conservative posture, gate by environment:
  full autonomy in the throwaway/local env where the fence is the guard; human gates
  on shared (merge-gated CI) and production (human-only) environments.*

### ADR-010: Cost Guardrail

- **Status:** Accepted (2026-06-27)
- **Context:** Autonomous agent operation risks **silent cost runaway** — a loop
  creating resources, or a misconfigured resource accruing charges. A budget alarm
  is the required early-warning safety net.
- **Decision:** An **AWS Budgets** monthly budget of **$20**, email alerts at
  **80% and 100%**. P0 = alert only (no automated budget *actions*). Mechanism =
  AWS Budgets (preferred over the legacy CloudWatch billing alarm).
- **Rationale:** P0 spend is dominated by S3 (small), so $20 sits just above the
  expected baseline and rings early on runaway. Budgets is the modern, flexible
  mechanism. Auto-stop actions are deferred (advanced; risk of disrupting
  legitimate work).
- **Consequences:**
  - An email is sent on threshold breach; a human investigates / triggers the kill
    switch (D10).
  - Raise the threshold as the project grows (dev compute, etc.).
- **General-doc rule derived:** *Every agent-automatable account needs a cost
  guardrail — an AWS Budget with email alerts set just above expected baseline. It
  is the early-warning for runaway autonomous spend; required, not optional.*

### ADR-011: Audit, Kill Switch & Failure/Drift Behavior

- **Status:** Accepted (2026-06-27)
- **Context:** Autonomous operation needs a black-box recorder, an emergency stop,
  and defined behavior when an `apply` fails or reality drifts from config.
- **Decision:**
  - **Audit:** a **CloudTrail trail → S3** (management events) — durable, auditable
    record of every API call (beyond the free 90-day Event History).
  - **Kill switch:** a human **deactivates the agent's access key** (auth-layer
    cutoff — every call stops instantly, infra untouched, reversible).
    **Console-only by design:** the admin is console-only (ADR-002) and the agent
    has no `iam:` over itself, so it cannot stop itself; the documented procedure is
    *Console → IAM → Users → `<agent-user>` → Security credentials → Deactivate*
    (CloudShell is the only console-session CLI alternative). No Deny-all policy, no
    standing automation.
  - **Failure:** on `apply` failure the agent **halts and surfaces the error** — no
    blind retry (avoids thrash); a deliberate next run or a human converges.
  - **Drift:** detection is **automatic** on every `plan` (refresh + diff);
    resolution is `apply` (config-wins). `local` auto-converges; `dev`/`prod` drift
    surfaces in the gated plan for human review (intent-dependent); frequent drift
    is a process smell to investigate, not to auto-paper-over.
- **Rationale:** matches the per-environment gating (ADR-009) and the console-only
  admin (ADR-002); keeps the safety net minimal and human-in-the-loop where intent
  matters.
- **Consequences:**
  - The kill switch needs console (or CloudShell) access — there is no local-CLI
    kill path, by design.
  - The CloudTrail trail adds a small ongoing S3 cost.
  - Unexpected `dev`/`prod` drift blocks at the gate until a human decides
    config-wins (`apply`) or reality-wins (update config / `apply -refresh-only`).
- **General-doc rule derived:** *Record everything (CloudTrail→S3); make the kill
  switch a documented console action that deactivates the agent's key (the agent
  cannot stop itself); halt-and-surface on failure; let plan/apply converge drift
  config-wins, with human review of unexpected drift at the gates.*

### ADR-012: Tagging & Naming Convention

- **Status:** Accepted (2026-06-27)
- **Context:** The fence's name-prefix scoping (ADR-005) and cost allocation
  (ADR-010) both need a consistent naming + tagging convention. Without it the
  fence has nothing to grip and cost cannot be broken down.
- **Decision:**
  - **Naming** — everything derives from `<project>`: resources
    `<project>-<env>-<resource>`; identities `<project>-agent`,
    `<project>-<env>-deployer`, `<project>-<env>-runtime`, `<project>-boundary`.
  - **Mandatory tags** on every resource, applied via Terraform `default_tags`:
    `Project = <project>`, `Environment = <env>` (local|dev|prod),
    `ManagedBy = terraform`.
- **Rationale:** the name-prefix is what the IAM fence scopes on (ADR-005); the
  tags drive cost allocation (D9 budget breakdown by Project/Environment) and
  signal IaC-managed ("don't hand-edit"). `default_tags` applies them
  automatically — no per-resource effort.
- **Consequences:** a resource off-convention falls outside the fence and the
  cost view — the convention is load-bearing, not cosmetic. Activate `Project`/
  `Environment` as cost-allocation tags in Billing.
- **General-doc rule derived:** *Derive all names from one `<project>` prefix and
  apply mandatory `Project`/`Environment`/`ManagedBy` tags via Terraform
  default_tags — the prefix is what the IAM fence grips, the tags are what cost
  allocation reads.*

### ADR-013: Secrets Handling

- **Status:** Accepted (2026-06-27)
- **Context:** The app needs secrets (e.g. an LLM API key). Where they live, who
  sets them, and who reads them must be decided so secrets never leak into git or
  Terraform state and the provisioning agent does not gain app-secret access.
- **Decision:**
  - **Store:** AWS **SSM Parameter Store** (SecureString) — free at our scale,
    sufficient for static keys. (Secrets Manager only when automatic rotation is
    needed; one secret can bundle many values for $0.40/mo.)
  - **Set the value:** a **human, out-of-band** (console/CLI) — secret *values* are
    never in Terraform or git (avoids secrets in state). Terraform may create the
    parameter container or reference it via a data source, but never holds the
    value.
  - **Read:** only the **runtime role** reads its env's secrets
    (`<project>-<env>-*`). The **agent does not** get secret-read — it provisions,
    it doesn't run the app (least privilege).
- **Rationale:** SSM SecureString is free and simple for a few static keys; keeping
  values out of Terraform/state closes the most common secret-leak path; scoping
  read to the runtime role keeps the DevOps agent out of app secrets.
- **Consequences:**
  - A bootstrap step: a human populates the SSM parameters per env after they exist.
  - The runtime role's policy adds `ssm:GetParameter*` on `<project>-<env>-*`
    (within the boundary).
  - Graduate to Secrets Manager if rotation/cross-region becomes a requirement.
- **General-doc rule derived:** *Keep secret values out of Terraform and git; store
  them in SSM Parameter Store (SecureString) set by a human out-of-band; grant read
  only to the runtime identity, never to the provisioning agent.*

## Appendix B: OIDC for Keyless CI Authentication

> Concept explainer (general, reusable). Governs the `dev` deploy path in ADR-003.

### What OIDC is

OpenID Connect (OIDC) is an identity-federation protocol. It lets AWS **trust an
external identity provider** — here, GitHub Actions — to vouch for *who is
calling*, **without any shared long-lived secret**. AWS supports it through
`sts:AssumeRoleWithWebIdentity`.

An **"OIDC role" is not a separate type** — it is an ordinary IAM role whose
**trust policy** trusts the GitHub OIDC provider. (Every IAM role has a
*permissions* policy = what it can do, and a *trust* policy = who may assume it;
only the trust policy makes a role "OIDC".)

### The problem it replaces

Before OIDC, CI authenticated to AWS by storing **long-lived IAM-user access keys
as CI secrets**:

- a *static* secret that lives indefinitely → high-value leak target
- broad blast radius on leak (valid until someone manually revokes it)
- manual rotation, easy to forget
- copied into every repo/pipeline that needs it

### How it works (the flow)

1. **One-time setup:** register GitHub's OIDC provider
   (`token.actions.githubusercontent.com`) as an IAM identity provider in the AWS
   account — this establishes trust in GitHub's token issuer.
2. A GitHub Actions job requests a short-lived **signed JWT** from GitHub that
   describes the run (repository, branch/ref, workflow, environment).
3. The job calls `sts:AssumeRoleWithWebIdentity` presenting that token.
4. AWS verifies the token signature against the registered provider **and** checks
   the role's **trust-policy conditions** (does the repo/branch match?).
5. On success, STS returns **short-lived temporary credentials**; the job uses
   them and they expire within the hour.

Nothing static is stored anywhere — the credential is minted per run and dies
with the run.

### Scoping: the trust policy is the security boundary

The trust policy's **conditions** decide *which* GitHub workflows may assume the
role. Pin them tightly — a loose `sub` lets unintended repos assume the role.

```json
{
  "Effect": "Allow",
  "Principal": { "Federated": "arn:aws:iam::<account-id>:oidc-provider/token.actions.githubusercontent.com" },
  "Action": "sts:AssumeRoleWithWebIdentity",
  "Condition": {
    "StringEquals": {
      "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
      "token.actions.githubusercontent.com:sub": "repo:<org>/<repo>:ref:refs/heads/<deploy-branch>"
    }
  }
}
```

- `:aud` (audience) = `sts.amazonaws.com` — always pin it.
- `:sub` (subject) = the exact repo + ref allowed to assume. **Never wildcard the
  repo.** Prefer `repo:<org>/<repo>:environment:<name>` to gate on a GitHub
  Environment, which can require reviewers before the job runs.

### Why use it in GitHub Actions

| | Long-lived keys in secrets | OIDC role |
|---|---|---|
| Stored secret | yes (static) | **none** |
| Credential lifetime | indefinite | **≤ 1 hour** (per run) |
| Leak blast radius | until manually revoked | expires on its own |
| Scoping | the key's whole policy | **per repo / branch / environment** via trust conditions |
| Rotation | manual | **n/a** (nothing to rotate) |
| Audit | "the CI key did it" | the specific repo/run is in the token |

In this project, `dev` deploys use an OIDC role (`<dev-deployer-role>`, ADR-003)
so **no AWS keys ever sit in GitHub** — the `dev` credential is ephemeral and
scoped to the deploy branch.

See also: [Configuring OpenID Connect in AWS (GitHub Docs)](https://docs.github.com/en/actions/deployment/security-hardening-your-deployments/configuring-openid-connect-in-amazon-web-services), [AWS — Create an OIDC identity provider](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html), [`aws-actions/configure-aws-credentials`](https://github.com/aws-actions/configure-aws-credentials).

## Appendix C: Permissions Boundaries

> Concept explainer (general, reusable). Governs ADR-006 (agent IAM self-management).

### What a permissions boundary is

A permissions boundary is an **IAM managed policy attached to a user or role that
sets the *maximum* permissions that identity can ever have.** It grants nothing on
its own — it only **caps**. The identity's effective permissions are the
**intersection**:

```
effective = (identity's own policies) ∩ (permissions boundary)   — then minus any explicit Deny
```

So an action is allowed only if **both** the identity's policy *and* the boundary
permit it. Attach a boundary that allows only `<region>` + `<project>-*`, and the
identity can never exceed that — regardless of what policies are later attached.

### How it differs from the things it's confused with

| Mechanism | Effect | Can it *grant*? | Scope | Needs Organizations? |
|---|---|---|---|---|
| Identity (permissions) policy | what an identity may do | **yes** | one identity | no |
| **Permissions boundary** | **ceiling** on one identity | no — caps only | one identity | **no** |
| SCP | ceiling on a whole account | no — caps only | account / OU | **yes** |
| Explicit `Deny` (in a policy) | hard-blocks specific actions | no — denies only | wherever attached | no |

Mental model: a **permissions boundary is "an SCP for a single identity"** — the
same "ceiling, never a grant" idea, but scoped to one user/role and working in a
plain single account.

### The "create but can't exceed" trick (why ADR-006 works)

This is what makes it safe to let an agent create IAM roles:

1. The agent gets `iam:CreateRole` **with a condition** that the request *must*
   attach the project boundary:

   ```json
   {
     "Effect": "Allow",
     "Action": ["iam:CreateRole", "iam:AttachRolePolicy", "iam:PutRolePolicy"],
     "Resource": "arn:aws:iam::<account-id>:role/<project>-*",
     "Condition": {
       "StringEquals": {
         "iam:PermissionsBoundary": "arn:aws:iam::<account-id>:policy/<project>-boundary"
       }
     }
   }
   ```

2. The agent is **explicitly denied** from weakening that lock — removing/changing
   a role's boundary, or creating users/access keys:

   ```json
   {
     "Effect": "Deny",
     "Action": [
       "iam:CreateUser", "iam:CreateAccessKey",
       "iam:PutRolePermissionsBoundary", "iam:DeleteRolePermissionsBoundary"
     ],
     "Resource": "*"
   }
   ```

   …plus a separate Deny protecting the **boundary policy itself** from edits
   (`iam:CreatePolicyVersion`, `iam:DeletePolicy`, `iam:SetDefaultPolicyVersion` on
   the `<project>-boundary` ARN).

Result: **every role the agent creates is born under the ceiling, and the agent
cannot remove or raise that ceiling.** Even if it tries to mint an
`AdministratorAccess` role, the boundary caps that role back down — and it can't
strip the boundary off. Escalation is structurally impossible, not merely
discouraged.

### Why use it

- The purpose-built way to **delegate IAM creation** (to an agent, a CI pipeline,
  a platform team) without handing over privilege escalation.
- Works in a **single account** — no Organizations required (unlike SCPs).

### Pitfalls

- A boundary **only caps; it never grants.** The identity still needs its own
  policies to do anything — boundary alone = zero permissions.
- It is **not retroactive** — apply it to new principals via the
  `iam:PermissionsBoundary` condition at creation time.
- If the bounded principal can edit or detach its own boundary, the wall is
  worthless — always pair it with the denies above.

See also: [AWS — Permissions boundaries for IAM entities](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html).

## Decision Backlog

Settled: **D1**–**D10** (→ ADR-001…011), **tagging/naming** (→ ADR-012), **secrets** (→ ADR-013).

All decisions settled; all body sections written; Goal 2 done:

- Body: Account Foundation, Human Bootstrap, and Worked Example are all filled.
- **Goal 2:** the project's PRD aligned to this guide (its "Architecture Alignment" section).

Follow-ups raised:

- **Project PRD updates:** (1) GitHub Actions deployment moves out-of-scope → in-scope (ADR-003); (2) Terraform state moves from local-file-per-env → remote S3 per env with S3-native lock (ADR-008).
- **Organizations upgrade:** explicitly deferred even at prod stand-up (ADR-004); revisit only if single-account policy separation becomes insufficient.
