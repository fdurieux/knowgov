# editor_tasks_jef

A synthetic, instance-shaped fixture for `tools/editor_tasks.py` (task-0377) on the public `jef_data_load`
subject. Nothing here names a person, an organisation or a client.

- `questions/questionnaire-jef_data_load-D3-ORG-0003.toml` is the questionnaire `harness/capture.py
  questionnaire --scenario D3` writes for the subject as it ships, as of 2026-11-29: six requirements the
  planted contracts leave at `proposed`. It is that command's output, unedited.
- `questions/evidence/jef_data_load/` holds one question's evidence, written by hand for the fixture: where
  the kit states the requirement.
- `code_map.toml` and `code/jef/data/` are the code leg. The two files are stand-ins that carry a citation
  header and nothing else. They bear the names of the public rebuild's modules, because the vendored rebuild
  is never edited and carries no `knowgov-keys:` header. Five of the six keys are cited; `JDL-075|statement`
  is cited nowhere, on purpose, so the tool's summary has a row.
- `questions.toml` and `.github/ISSUE_TEMPLATE/answer.yml` are the knowledge probe's, so the fixture is a
  whole instance to `harness/questions.py`. The form's repository is an example, never opened by a check.
- `knowledge-tasks.md` and `editor/project.json` are the tool's output, checked in:
  `tests/test_editor_tasks.py` holds them to what a run writes. Each question ends with its answer links, the
  example form's URL once per verdict (task-0379).

The subject has no capture, so this fixture shows open questions only. Captured answers, their reviews and a
"nobody knows" are held on `tools/fixtures/knowledge_probe` by the same test.

Regenerate after a deliberate change to the tool:

```bash
KG_SUBJECT=subjects/jef_data_load KG_SUBJECTS=subjects/jef_data_load \
  python tools/editor_tasks.py --instance tools/fixtures/editor_tasks_jef
```
