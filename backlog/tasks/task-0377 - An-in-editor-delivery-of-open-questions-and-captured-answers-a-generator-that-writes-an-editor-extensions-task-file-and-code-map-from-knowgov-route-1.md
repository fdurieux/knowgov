---
id: TASK-0377
title: >-
  An in-editor delivery of open questions and captured answers: a generator that
  writes an editor extension's task file and code map from knowgov (route 1)
status: Done
assignee: []
created_date: '2026-11-29T15:45:00Z'
updated_date: '2026-11-29T16:09:23Z'
labels:
  - capture
  - 1.1.0
dependencies: []
priority: medium
ordinal: 366000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
A session assessed the maintainer's private VS Code guidance extension against knowgov's capture path on 2026-11-29. It read the extension at its 0.4.0 and ran nothing. The extension carries knowledge from an author to a person working in the code, through a backlog.md of tasks and a project.json mapping each task to a file and symbols, shown as gutter markers with inline actions and progressive hints. It has no question, no identity and no exportable answer, so it cannot capture; it can deliver. Route 1 needs no change to the extension: a generator in the instance writes its backlog.md and its project file from knowgov, one task per open question or captured answer, each mapped to the code file its key is cited in (code_map.toml, header citations, symbols empty at file level). A developer opening that file sees what is still unknown about it, or what a colleague said. The value is timing: the question appears while the person is in the code it concerns, not in a 197-item questionnaire. Read-only towards knowgov: it reads pending_questions, question_evidence and who_knows (or their files) and writes only the extension's two files in the instance. Recommended first on the public jef_data_load subject. Route 2 (an answer action in the extension) is a separate, gated task.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A generator under tools/ writes the two files from an instance's open questions and captured answers, deterministically, with a --check mode; it reads knowgov's files or read-only tools only and writes nothing into the store, the captures or the register
- [x] #2 Each task names its key, the question or the captured answer verbatim with its handle and date, and its evidence path; each is mapped to the code file the key is cited in, file-level, and a key cited in no file is listed in a summary, never guessed onto one
- [x] #3 It runs on the public jef_data_load subject and its output is checked in a test; the docs say how an instance points the extension at the files
- [x] #4 The extension is named only as a private tool of the maintainer in this public repository; nothing of its code is copied
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. Read harness/questions.py, citation.py, code_map.py and the capture and review files; reuse their readers.
2. tools/editor_tasks.py: one task per subject and key (open question, or captured answers), mapped file-level to the code files whose header cites the key; --check; cli_exit.
3. A jef_data_load fixture (scenario D3's questionnaire as capture.py writes it, citing stand-ins), its output checked in; captured answers held on the knowledge probe.
4. tests/test_editor_tasks.py, the instance README section, the changelog line.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Built in tools/editor_tasks.py. Choices made while building:
- A captured answer is an open checklist item, not a ticked one: the extension hides a ticked task, and the point is to show the answer at the code.
- A rejected answer, and a nobody-knows whose gap a review closed, are left out and counted; the latest review on file rules.
- Task ids are KQ-<n> and KA-<n>, n eight digits hashed from subject and key, so an id is stable across runs and a question keeps its number once answered.
- Free text is written verbatim: on the entry line when it is one plain line, else in a fenced block, where the extension's reader takes no anchor or link from it; a text holding both fence markers is not written and is listed.
- who_knows is not read: holders are personal identifiers and the task needs the handle only, which the capture carries.
- The vendored J-F rebuild carries no knowgov-keys header and is never edited, so the fixture's code leg is two citing stand-ins named after its modules; jef_data_load has no capture, so captured answers are held on tools/fixtures/knowledge_probe.
- An output over what the extension reads (200 mappings, 2000 tasks, 512 KiB, 64 KiB, read from its 0.4.0) exits 2.
- Not built: a per-handle view (--handle), symbol-level mapping.
Verification: tests/test_editor_tasks.py, 12 tests, pass with the pins (rdflib 7.6.0) on CPython 3.13; the generated files were also read by the extension's own compiled parser locally (6 tasks, 5 mappings, no warning), which is not a test in this repository. The whole suite was run once before three guard fixes (adopter docs, clock list, complexity); the four affected modules pass after them.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
tools/editor_tasks.py writes a Markdown task file and a JSON project file for the maintainer's private VS Code guidance extension from an instance's questionnaires, captures, reviews and header citations: one task per subject and key, an open question or the captured answers verbatim with handle, date, standing and record, mapped file-level to each code file citing the key. A key no file cites is a task on no file, listed in the summary and on stdout. Files only in, its two files only out, deterministic, --check exit 1 on a difference, exit 2 when it cannot run; a file it did not write is never overwritten. Held by tests/test_editor_tasks.py on tools/fixtures/editor_tasks_jef (jef_data_load, scenario D3: 6 questions, 5 mapped to 2 files, 1 uncited; output checked in) and on the knowledge probe (answers, a rejection, a closed nobody-knows). Docs: instance/README.md, Showing questions and answers beside the code. Follow-ups, not started: task-0378 (route 2, gated); a per-handle view; whether developers open the markers is unmeasured.
<!-- SECTION:FINAL_SUMMARY:END -->
