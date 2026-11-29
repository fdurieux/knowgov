---
id: TASK-0378
title: >-
  An in-editor answer action: open answer_link's prefilled issue form from an
  editor extension (route 2, gated)
status: To Do
assignee: []
created_date: '2026-11-29T15:45:00Z'
updated_date: '2026-11-29T15:46:00Z'
labels:
  - capture
  - parked
dependencies:
  - TASK-0377
priority: low
ordinal: 367000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Route 2 of the 2026-11-29 assessment of the maintainer's private VS Code guidance extension. Route 1 is the task before this one. The extension gains one action on a question's task, 'Answer this question', that opens the prefilled GitHub issue form knowgov's answer_link computes, behind the extension's usual confirmation. The person submits in GitHub under their own account, and the instance's issue reader and capture.py ingest record the answer as today (decision-0046). knowgov stays unchanged and read-only; the extension records no answer. Gated on three things: evidence from route 1 that developers open the markers; the maintainer's spec amendment to the extension, which is specified as a learner's coach with no passive tracking and no shared records, so a professional elicitation mode is a second product purpose; and a licence an adopter can use, the extension being UNLICENSED today. Not reused: the extension's learning journal (hardcoded, deterministically graded questions), its guidance ratings (help style, not truth) and its AI assessment as a question generator (a model proposing questions from code is a new basis in knowgov and needs its own decision).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Started only after route 1's evidence and the maintainer's written go on the spec amendment and the licence
- [ ] #2 The action opens answer_link's URL and nothing else: no answer is stored by the extension or by knowgov's reader
- [ ] #3 decision-0046's handle and verdict rules hold unchanged; a test drives the action's URL against answer_link's output
<!-- AC:END -->
