# Software Factory Terminology

> Last updated: 2026-12-01

## TL;DR

Definitions of terms used across Software Factory (SF). Use this glossary
when reading or writing SF guidance. Follow the linked guides for procedures.

## Table of Contents

- [Guardrails](#guardrails)
- [Verification](#verification)

## Guardrails

**Guardrails** set limits on what agents are allowed to do. Permissions,
approval requirements, and repository rules can enforce those limits.

For example, SF reserves file deletion for the owner. The Claude Code deny
rule `Bash(rm:*)` blocks direct `rm` commands through Claude Code's Bash tool.

See [owner-only deletion and cleanup](factory-os/landing.md#post-merge-cleanup)
and [Claude Code project settings](.claude/README.md).

## Verification

**Verification** checks whether a change meets the project's requirements and
acceptance criteria. It includes tests, static analysis, and other checks run
locally or through CI/CD. Each project defines which checks run, when they run,
and which failures block progress.

Orbit engineering is one way to organize verification across environments.

See [project verification](factory-os/execution.md#active-the-wo-loop) and
[orbit engineering](factory-os/orbit-engineering.md).
