---
id: TASK-0377
title: >-
  An in-editor delivery of open questions and captured answers: a generator that
  writes an editor extension's task file and code map from knowgov (route 1)
status: To Do
assignee: []
created_date: '2026-11-29T15:45:00Z'
updated_date: '2026-11-29T15:46:00Z'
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
- [ ] #1 A generator under tools/ writes the two files from an instance's open questions and captured answers, deterministically, with a --check mode; it reads knowgov's files or read-only tools only and writes nothing into the store, the captures or the register
- [ ] #2 Each task names its key, the question or the captured answer verbatim with its handle and date, and its evidence path; each is mapped to the code file the key is cited in, file-level, and a key cited in no file is listed in a summary, never guessed onto one
- [ ] #3 It runs on the public jef_data_load subject and its output is checked in a test; the docs say how an instance points the extension at the files
- [ ] #4 The extension is named only as a private tool of the maintainer in this public repository; nothing of its code is copied
<!-- AC:END -->
