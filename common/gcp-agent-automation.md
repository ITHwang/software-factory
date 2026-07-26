# GCP Agent-Automation

> Last updated: 2026-07-26

## TL;DR

The GCP twin of [`aws-agent-automation.md`](aws-agent-automation.md): how to
configure a GCP project so a coding **agent can run DevOps/IaC unattended** *safely*
— identity, IaC, deploy, and guardrails. Each ruling below (a **GADR**) mirrors the
intent of an AWS ADR from that guide; where the two differ for GCP work, **this guide
wins**, while the AWS guide remains the conceptual SoT for the *intents* the GADRs
mirror.

**Use this when:**
- handing an agent a GCP identity to run Terraform / `gcloud` on your behalf
- bootstrapping a new project's GCP setup from nothing
- choosing a low-cost serving shape on GCP (Cloud Run + GCS + serverless Postgres)

## Table of Contents

| Phase | Section |
|-------|---------|
| 1. Shape | [Reference deployment shape](#reference-deployment-shape-low-traffic-default) |
| 2. Decisions | [GADR ledger](#gadr-ledger-mirrors-aws-adr-intents) |
| 3. Patterns | [Storage & delivery](#storage--delivery--the-signed-url-pattern) · [Persistence boundary](#persistence-boundary) · [Compute & batch](#compute--batch) · [Production deployment authority](#production-deployment-authority) · [Cross-origin auth wiring](#cross-origin-auth-wiring) |
| 4. Cost | [Cost posture](#cost-posture-verify-with-the-pricing-calculator-at-kickoff) |

## Reference deployment shape (low-traffic default)

A serving shape that stays near $0 until traffic justifies more:

```text
Static/edge-hosted frontend
    | API/auth requests (see cross-origin wiring below)
    v
Cloud Run API (scale-to-zero) ──────▶ serverless Postgres
    | authorize (tier + permission) →   (serving projections only)
    | mint short-lived GCS V4 signed URL (5–15 min)
    v
Private GCS buckets (SoT: raw · parsed · historical · analytics · artifacts)
    ^
    | direct browser download via the signed URL
Browser
```

Not deployed by default (each a documented upgrade path): **external ALB / Cloud
CDN** (~$18/mo forwarding-rule floor — unjustified at low traffic) and **Cloud SQL**
(~$8–12/mo floor; the managed-GCP upgrade path from a serverless Postgres provider).

## GADR ledger (mirrors AWS ADR intents)

| # | Ruling | Notes |
|---|---|---|
| GADR-001 | **Single GCP project per environment set**; per-project agent service account | mirrors ADR-001; Organizations deferred |
| GADR-002 | **Human bootstrap (owner-only):** create project + billing link, agent SA, role grants, WIF pool for the repo, any external managed-service accounts, budget alert | mirrors ADR-002; agents never self-provision identity |
| GADR-003 | **CI deploy via Workload Identity Federation** (keyless GitHub Actions → environment-scoped deploy SA); production authority follows the orbit-3 maturity × change-risk posture | extends ADR-003's OIDC intent with the Factory OS orbit-3 gradient |
| GADR-005/006 | **Fence:** GCP has no permissions-boundary primitive — approximate with least-privilege role grants on the agent SA + project-scoped custom roles; review the grants at each infra initiative's kickoff | weaker analogue, stated honestly |
| GADR-008 | **Terraform:** google provider; remote state in a **GCS backend** per env (native state locking); never in git | mirrors ADR-008 |
| GADR-010 | **Budget alert** at a hard monthly ceiling — alerts **do not auto-stop resources**; pair with the kill-switch runbook | mirrors ADR-010 |
| GADR-011 | **Cloud Audit Logs** (admin activity default-on) + console kill-switch runbook | mirrors ADR-011 |
| GADR-012 | **Naming/labels:** `<project>-<env>-<resource>`; env vars `<PROJECT>_*` | mirrors ADR-012 |
| GADR-013 | **Pick one region and co-locate** region-sensitive resources (Cloud Run + GCS). Cloud Run's free allowance is a **spend-based discount** (computed at us-central1 Tier-1 rates), not US-region-gated — a non-US region at low traffic stays within/near it | corrects a common US-only misreading |

## Storage & delivery — the signed-URL pattern

- **URI ≠ URL:** the DB stores canonical `gs://…` URIs (+ sha256); fetchable HTTPS
  URLs are minted at response time by the storage adapter's scheme dispatch. **Signed
  URLs are bearer credentials — never persisted.**
- **Default delivery:** backend authorizes (tier + file permission) → mints a **GCS
  V4 signed URL (5–15 min TTL)** → browser downloads **direct from private GCS**.
  Bytes never transit Cloud Run; no LB required.
- **Bundles:** user-facing download bundle = pre-built ZIP in GCS + one signed URL ·
  browser-runtime bundle (manifest + child assets) = **per-object signed URLs
  rewritten into the response manifest** (`files[].url`) — a ZIP is not a substitute
  for runtime child fetches.
- **Buckets always private** (uniform bucket-level access). Truly-public immutable
  assets later = a separately governed public path, never a weakened artifact bucket.
  **Bucket CORS** must allowlist the exact frontend origins (browsers fetch signed
  URLs cross-origin).
- **Scale path:** Cloud CDN + external ALB (single object → CDN signed URL · bundle →
  CDN signed cookies with a `URLPrefix` policy; private GCS via IAM). Adopting it is
  a cost decision, not a design change.

## Persistence boundary

> Object storage (GCS) is the source of truth for collected, parsed, historical, and
> internal analytical data. The serving database contains **only the serving
> projections** required by the currently deployed public service.

Concretely: raw external responses, original attachments, parsed intermediates, full
historical snapshots, and analytics datasets live in GCS; the serving DB holds
current rows, users/sessions, and attachment **metadata + canonical `gs://`
pointers** — never the bytes, never the archive.

## Compute & batch

- **API:** a Cloud Run service (containerized app), scale-to-zero; run DB migrations
  on deploy; LLM/API keys as secrets with spend caps set *before* the URL is shared.
- **Batch:** **Cloud Scheduler → Cloud Run Job** for periodic pipelines, inside the
  same WIF/SA fence as the API.

## Production deployment authority

Production is always deployed by a short-lived, environment-scoped CI identity; neither
the coding agent nor a human operator receives a standing production key. What changes
with product maturity is **who may authorize the CI run**, not whether repeatable work is
automated. Apply the
[`orbit-3 maturity × change-risk gradient`](../factory-os/orbit-engineering.md#autonomy--the-orbit-gradient):

- **Pre-user, low-blast-radius MVP:** an explicit project ruling may let the agent trigger
  the production workflow and perform verification, diagnosis, and rollback autonomously.
- **As consequences grow:** require human notification, then promotion approval, then
  human ownership of release timing, migrations, and irreversible recovery. Change risk
  may move a single deployment outward even when the product baseline remains low.
- **At every posture:** human-owned bootstrap and IAM grants, repository/ref-scoped WIF,
  separate deploy/runtime service accounts, auditable deploys, rollback and backup,
  budget alerts, and a human-operated kill switch remain mandatory.

The MVP exception expires when production gains meaningful active users, irreplaceable
data, revenue or service obligations, material traffic/cost, or concurrent deployers.
Elapsed time alone is not a maturity signal. Adding dev/QA/staging later changes the
promotion path, not the production identity model.

## Cross-origin auth wiring

When the frontend and the API live on different origins and sessions ride
httpOnly cookies: prefer a **frontend-host rewrite proxy for `/api/*`** (the cookie
stays first-party; no CORS; the API contract is unchanged). Alternatives, in
descending order of preference: a `SameSite=None` cookie (fragile under third-party
cookie policies) · switching to bearer tokens (a contract change, not a wiring fix).

## Cost posture (verify with the pricing calculator at kickoff)

At low traffic: Cloud Run ≈ $0 (within/near the spend-based allowance) · GCS ≈ $0–1
(few GB) · serverless Postgres free tier ≈ $0 (sub-GB serving data) · ALB/CDN and
Cloud SQL not deployed. References:
[Cloud Run pricing](https://cloud.google.com/run/pricing) ·
[LB pricing](https://cloud.google.com/load-balancing/pricing) ·
[Cloud CDN pricing](https://cloud.google.com/cdn/pricing) ·
[GCS signed URLs](https://cloud.google.com/storage/docs/access-control/signed-urls) ·
[Cloud SQL pricing](https://cloud.google.com/sql/pricing)
