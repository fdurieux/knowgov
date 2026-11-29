---
id: TASK-0379
title: >-
  editor_tasks: a task placed by the files its evidence names, the answer link
  in each open question, one owner's questionnaires
status: Done
assignee: []
created_date: '2026-11-29T18:40:18Z'
updated_date: '2026-11-29T18:41:18Z'
labels:
  - capture
  - 0.10.1
dependencies:
  - TASK-0377
priority: medium
ordinal: 368000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
task-0377's tool places a task on a code file only through a knowgov-keys header. An instance whose code cannot carry one (generated, frozen or another party's files) gets every task on no file, though each question's evidence file names the files it rests on. Three additions to tools/editor_tasks.py, none a contract (a tool's options, decision-0016 point 3), meant for 0.10.1: an opt-in placement by the evidence's path tokens with a threshold, the default unchanged; the answer form's prefilled URL in each open question's task, as harness/questions.py link computes it; and a filter to one owner unit's questionnaires. The maintainer, 2026-11-29: 'as advised, do all three'.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 With --place-by headers,evidence a key's task is placed on each code file its evidence file names at least --min-cites times, the file under the code map's root and in its include, matched by path token and never by free text; each placement says what made it, the header or the evidence with its count; a key placed by neither stays in the summary
- [x] #2 The default, headers, places by header alone: the checked-in fixture's project file does not move
- [x] #3 Each open question's task carries the answer form's URL per verdict, equal to the one harness/questions.py link computes; nothing is written but the two files
- [x] #4 tests/test_editor_tasks.py holds the token match, two files at different counts, the threshold, the default and the links on public fixtures; the instance README and the changelog say it
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. tools/editor_tasks.py: named() counts path tokens against the code map's files; placements() joins headers and evidence; --place-by, --min-cites, --owner.
2. answer_links(): questions.link per verdict on each open item.
3. tests on the knowledge probe with a synthetic evidence file; the J-F fixture regenerated for the links.
4. README paragraph, changelog line.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Choices made while building:
- A token names a file when it is the file's path under the code root, a longer path ending in it (a link, a path from a parent folder), or a trailing part of that path, cut at a slash, that one code file alone has. A name two files share names neither; case is kept.
- The answer link is four URLs, one per verdict, the statement empty: questions.link needs a verdict, and one prefilled verdict would steer the answer.
- --owner was added beyond the brief: an instance with several units' questionnaires passes the extension's limit of 200 task-to-file mappings, and the maintainer's use is one unit.
- The link moved the checked-in task file of tools/fixtures/editor_tasks_jef (four lines per question); its project file is byte-identical, so the default placement did not move.
- A link that cannot be computed (no template, a key asked twice without scenario and owner) leaves the item without one and the run names why once.
Verification: tests/test_editor_tasks.py, 20 tests, pass with the rdflib pins on CPython 3.13, with test_complexity, test_clock, test_adopter_docs, test_release and test_reverse_engineering_guide. The whole suite was not run locally.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
tools/editor_tasks.py gains --place-by headers,evidence with --min-cites N: a task also lands on each code file its key's evidence file names N times or more, by path token (named()), each placement saying header or evidence with its count, the summary counting both; the default headers is unchanged. Each open question's task ends with the answer form's URL per verdict, equal to questions.link's. --owner keeps one unit's questionnaires. Held by tests/test_editor_tasks.py on the knowledge probe and the J-F fixture. A tool's options, no contract. Known limit: the extension reads at most 200 task-to-file mappings, so a low threshold on a large questionnaire is refused; the threshold for an instance is chosen from a measurement on it.
<!-- SECTION:FINAL_SUMMARY:END -->
