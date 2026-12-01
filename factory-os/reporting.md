# Reporting to the owner

> Last updated: 2026-12-01

## TL;DR

Use this guide when briefing the owner in chat, choosing how to deliver a
report, or preparing the final HTML. The [orchestrator guide](orchestrator.md)
defines who handles owner communication. The [documentation guide](documentation.md#reports--where-agents-write-for-humans)
defines where final reports are stored and indexed.

## Table of Contents

- [Briefs and reports](#reports)
- [Delivery](#delivery)
- [Preparing a report](#preparing-a-report)
- [Final reports](#final-reports)

## Reports

- **Between the owner and orchestrator**, a **brief** is a chat message, such as a
  question, answer, or update. A **report** is the artifact the orchestrator
  presents for the owner to understand the work and decide. These meanings
  apply to that conversation. Agents choose their own terms for internal
  communication.

### Delivery

- Use a live review page when the owner can reach it, or a single
  file the owner can open and respond to in chat. Either may load resources
  from the internet.

### Preparing a report

- **Put decisions first.** Lead with what the owner needs to know or decide.
  Keep the work history and supporting detail further down. Use language the
  owner can follow and provide the context needed to judge each claim.
- **Show the whole result in each review round.** Mark what changed and use
  whatever medium helps the owner judge it, such as a comparison, measurement,
  image, or clip. The orchestrator reads the report and checks the rendered
  result as the owner will see it, including on a phone when the owner uses one.
- **Sort by who must act.** If work cannot continue without the owner's decision,
  the orchestrator sends a brief and waits on the affected work. Other decisions
  for the owner go at the top of the report. Resolve what is within the agent's
  authority and explain the resolution where it helps the owner.

### Final reports

- Save each new final report as a single HTML file.
- **One current report per topic.** A revision updates it in place; git keeps the old versions. Every path the owner already
  opens stays current.
- **Drafts are consolidated before review.** Reports written during implementation are drafts. Before a WO's review, its agent
  consolidates them into one or more final reports, each complete on its own — clear, concise and precise for the next agents.
  Number new final reports from 01 within the set and update links to point to them.
  Keep drafts in ignored output. A report that already landed is updated in place; git keeps
  its old versions.
