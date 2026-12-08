---
id: TASK-0381
title: 'editor_tasks: the tool''s own cost grows with the square of the question count'
status: To Do
assignee: []
created_date: '2026-12-08T23:01:40Z'
labels:
  - capture
dependencies: []
priority: low
ordinal: 370000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
tools/editor_tasks.py was measured on 2026-11-30: its own cost grows with the square of the question count, about 5 s at 111 questions and about 90 s at 700. Separately, the 512 KiB task-file bound (`LIMITS`) caps one run at about 300 questions. The largest set today is 111 questions, and `--owner` already splits a run by unit, so nothing is blocked. Maintainer ruling, 2026-12-08 ("all as advised" on "record a task, build nothing yet"): the task is recorded and not built before an instance comes near 300 questions in one run (that trigger is also where the bound, not the time, stops a run). The quadratic shape is not located: the work done per question is read from `named` (scans the whole code-file list per path token), `placements` and `_tasks`, but none was profiled, so the first step is a profile, not a guess.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The run time at 700 questions is measured before and after the change and both figures are stated in the task's final summary
- [ ] #2 The cost is shown to grow no faster than linearly in the question count over at least three set sizes up to 700, stated with the figures
- [ ] #3 The output is byte-identical on the existing fixtures (tools/fixtures/editor_tasks_jef and the knowledge probe) and `--check` is green
- [ ] #4 No bound of `LIMITS` is changed, for either `--extension` value
- [ ] #5 tests/test_editor_tasks.py passes and python tests/run_tests.py is green
<!-- AC:END -->
