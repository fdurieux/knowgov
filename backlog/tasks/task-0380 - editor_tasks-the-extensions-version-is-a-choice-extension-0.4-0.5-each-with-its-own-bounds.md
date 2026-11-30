---
id: TASK-0380
title: >-
  editor_tasks: the extension's version is a choice, --extension 0.4|0.5, each
  with its own bounds
status: Done
assignee: []
created_date: '2026-11-30T12:49:39Z'
updated_date: '2026-11-30T12:52:22Z'
labels:
  - capture
dependencies:
  - TASK-0379
priority: medium
ordinal: 369000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
tools/editor_tasks.py refused an output over four bounds held as one silent constant, the private extension's as of its 0.4. The extension's 0.5 raised two of them (task-to-file mappings 200 to 2000, project file 64 KiB to 512 KiB) after task-0379's measurement showed 231 mappings for 111 questions at the lowest evidence threshold. The version the files are written for becomes an explicit option, default 0.5; 0.4 keeps the old bounds. A tool's option, no contract. Not in 0.10.1, which shipped with the 0.4 bounds.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 --extension 0.4 allows 2000 tasks, 200 mappings, a 512 KiB task file and a 64 KiB project file; --extension 0.5, the default, allows 2000, 2000, 512 KiB and 512 KiB; an output over a bound is refused, exit 2, naming each bound passed and the version
- [x] #2 tests/test_editor_tasks.py covers both versions: the boundary accepted and one past it refused for the mappings, the project file's bytes, an unknown version, and the same files under both when under both bounds
- [x] #3 The instance README and the changelog say it; the extension is named only as the maintainer's private extension
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. LIMITS by version and EXTENSION in tools/editor_tasks.py; _within_limits names the version and, when a newer one would take the output, that version.
2. --extension, default 0.5.
3. Tests for both versions; README, changelog.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The bounds are a table, LIMITS, keyed by the version string; build() takes extension, default EXTENSION. A refusal names each bound passed with the version, and suggests --extension 0.5 only when 0.5 would take the output. Tests build a 201-mapping and a 200-mapping instance from the knowledge probe (a generated questionnaire and one code file citing its keys): 201 refused for 0.4 and written for 0.5, 200 accepted by both, the command exits 2 and writes nothing when refused. The project-file byte bound is tested with the other bounds lifted, since 700 questions with their four links each pass the 512 KiB task-file bound first: with answer links the task file, not the mappings, is the binding bound at about 300 open questions per run. Verification: tests/test_editor_tasks.py, 24 tests, with test_complexity, test_clock, test_adopter_docs, test_release and test_reverse_engineering_guide, pass with the rdflib pins on CPython 3.13. The whole suite was not run locally.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
tools/editor_tasks.py takes --extension 0.4|0.5, default 0.5, and refuses an output past that version's bounds (LIMITS): 0.4 2000 tasks, 200 mappings, 512 KiB task file, 64 KiB project file; 0.5 2000, 2000, 512 KiB, 512 KiB. The refusal names each bound passed and the version, and the newer version when it would take the output. Under both bounds the files are identical, so the checked-in fixture does not move. Known limit: with four answer links per question the 512 KiB task file is reached at about 300 open questions in one run; --owner narrows it.
<!-- SECTION:FINAL_SUMMARY:END -->
