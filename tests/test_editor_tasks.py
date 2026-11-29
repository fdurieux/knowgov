"""Task-0377: tools/editor_tasks.py writes a task file and a project file for the maintainer's private VS Code
guidance extension from an instance's open questions and captured answers. Held on two fixtures: the public
jef_data_load subject (tools/fixtures/editor_tasks_jef, whose checked-in output is the tool's, byte for byte) for
open questions and the code mapping, and the knowledge probe for captured answers, their reviews and a nobody-knows.
The tool reads files and writes its two files only; it maps a task to the files whose header cites its key and never
guesses a file for a key none cites."""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "harness"), str(ROOT / "tools"), str(ROOT / "tests")]
import citation  # noqa: E402
import editor_tasks  # noqa: E402
from _skip import need_rdflib  # noqa: E402

JEF = ROOT / "tools" / "fixtures" / "editor_tasks_jef"
JEF_SUBJECT = ROOT / "subjects" / "jef_data_load"
PROBE = ROOT / "tools" / "fixtures" / "knowledge_probe"
PROBE_SUBJECT = PROBE / "subjects" / "knowledge_probe"
QUESTIONNAIRE = "questions/questionnaire-jef_data_load-D3-ORG-0003.toml"
B, P = editor_tasks.BACKLOG, editor_tasks.PROJECT


class _Env:
    def __init__(self, subjects: Path, instance: Path):
        self.set = {"KG_SUBJECTS": str(subjects), "KG_INSTANCE": str(instance)}

    def __enter__(self):
        self.old = {k: os.environ.get(k) for k in self.set}
        os.environ.update(self.set)

    def __exit__(self, *exc):
        for k, v in self.old.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)


def _jef(out: Path | None = None) -> dict:
    with _Env(JEF_SUBJECT, JEF):
        return editor_tasks.build(str(JEF), (out or JEF).resolve(), B, P, None)


def _probe(inst: Path = PROBE, subject: Path = PROBE_SUBJECT, out: Path | None = None, prefix: str | None = None) -> dict:
    with _Env(subject, inst):
        return editor_tasks.build(str(inst), (out or inst).resolve(), B, P, prefix)


def _tree(root: Path) -> dict[str, str]:
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob("*")) if p.is_file()}


def _tasks(text: str) -> dict[str, str]:
    """Task id -> its block of lines, as the extension's reader cuts them: a checklist line and what is indented under it."""
    out, cur = {}, None
    for line in text.splitlines():
        if line.startswith("- [ ] ["):
            cur = line.split("[", 2)[2].split("]", 1)[0]
            out[cur] = line
        elif cur and line.startswith("  "):
            out[cur] += "\n" + line
        elif line.strip():
            cur = None
    return out


def test_the_jef_output_checked_in_is_what_a_run_writes():
    rep = _jef()
    assert editor_tasks.differing(rep, JEF) == [], editor_tasks.differing(rep, JEF)
    assert (rep["questions"], rep["answers"], rep["topics"], rep["code_files"]) == (6, 0, 5, 2), rep
    assert _jef()["files"] == rep["files"]   # the same files, the same bytes


def test_each_jef_task_names_its_key_its_question_and_its_evidence_path():
    rep = _jef()
    doc = tomllib.loads((JEF / QUESTIONNAIRE).read_text(encoding="utf-8"))
    tasks = _tasks(rep["files"][B])
    assert len(tasks) == len(doc["item"]) == 6 and all(t.startswith("KQ-") for t in tasks)
    for it in doc["item"]:
        [block] = [b for b in tasks.values() if f"**Key:** {it['key']}, subject jef_data_load" in b]
        assert f"**Hint:** {it['question']}" in block
        assert all(f"**Held when asked:** {k}" in block for k in it["known"]), it["key"]   # verbatim, the planted wording
        assert f"owner unit ORG-0003, scenario D3, level {it['level']}, in {QUESTIONNAIRE} (2026-11-29)" in block
    with_evidence = [b for b in tasks.values() if "**Evidence:**" in b]
    assert len(with_evidence) == 1 and "questions/evidence/jef_data_load/JDL-047%7Cstatement.md" in with_evidence[0]
    assert (JEF / "questions/evidence/jef_data_load/JDL-047%7Cstatement.md").is_file()


def test_a_task_is_mapped_file_level_to_the_files_citing_its_key_and_an_uncited_key_to_none():
    rep = _jef()
    project = json.loads(rep["files"][P])
    assert project["version"] == 1 and project["backlog"] == B
    tasks = _tasks(rep["files"][B])
    key_of = {tid: block.split("**Key:** ", 1)[1].split(",", 1)[0] for tid, block in tasks.items()}
    cites = {f"code/{p.relative_to(JEF / 'code').as_posix()}": citation.read(p) for p in sorted((JEF / "code").rglob("*.py"))}
    want = sorted((k, f) for f, keys in cites.items() for k in keys)
    got = sorted((key_of[t["task"]], t["file"]) for t in project["topics"])
    assert got == want and len(got) == 5, (got, want)
    assert all(t["symbols"] == [] and t["skills"] == [] and (JEF / t["file"]).is_file() for t in project["topics"])
    [uncited] = rep["uncited"]
    assert uncited["key"] == "JDL-075|statement" and uncited["task"] not in {t["task"] for t in project["topics"]}
    assert "**Code:** cited in no code file" in tasks[uncited["task"]]
    assert f"- cited in no code file, so on none: JDL-075|statement (jef_data_load, {uncited['task']})" in rep["files"][B]
    assert "cited in no code file: JDL-075|statement" in editor_tasks.render(rep)


def test_the_jef_questionnaire_is_capture_pys_own_output():
    """The fixture's questionnaire is what `capture.py questionnaire --scenario D3` writes for the subject as it ships."""
    need_rdflib()
    env = {**os.environ, "KG_STORE": "rdflib", "KG_SUBJECT": str(JEF_SUBJECT), "KG_CLOCK": "pinned", "KG_TODAY": "2026-11-29"}
    for k in ("KG_SUBJECTS", "KG_INSTANCE", "KG_REGISTER", "KG_RDFLIB_FILE"):
        env.pop(k, None)
    with tempfile.TemporaryDirectory() as td:
        p = subprocess.run([sys.executable, str(ROOT / "harness" / "capture.py"), "questionnaire", "--scenario", "D3", "--out", td],
                           env=env, cwd=ROOT, capture_output=True, text=True, timeout=900)
        assert p.returncode == 0, p.stdout[-2000:] + p.stderr[-2000:]
        [f] = sorted(Path(td).glob("*.toml"))
        assert f.name == Path(QUESTIONNAIRE).name and f.read_bytes() == (JEF / QUESTIONNAIRE).read_bytes()


def test_a_captured_answer_is_verbatim_with_its_handle_date_standing_and_record():
    rep = _probe(prefix="code")
    tasks = _tasks(rep["files"][B])
    [currency] = [b for b in tasks.values() if "**Key:** quote|currency," in b]
    assert "- [ ] [KA-" in currency
    assert "**Hint:** employee-1 answered on 2026-11-05 (approved by employee-2 on 2026-11-07): EUR" in currency
    assert "**Record:** subjects/knowledge_probe/captures/2026-11-05-ORG-0002-employee-1.toml" in currency
    assert "**Hint:** contractor-9 answered on 2026-11-06 (proposed until reviewed): EUR" in currency
    assert "**Code:** code/quote.py" in currency
    project = json.loads(rep["files"][P])
    assert sorted(t["file"] for t in project["topics"]) == ["code/quote.py", "code/quote.py"]


def test_a_rejected_answer_and_a_closed_nobody_knows_are_left_out_and_counted():
    rep = _probe(prefix="code")
    text = rep["files"][B]
    assert "quote|validity_days" not in text   # rejected by employee-2 on 2026-11-07, and its questionnaire item is answered
    assert "nobody knows" not in text.split("## Summary")[0]   # employee-1's on rate|rounding: employee-3 closed its gap
    assert rep["left"] == {"rejected": 1, "closed": 1}
    assert "- left out: 1 rejected answer(s), 1 nobody-knows closed by a review" in text
    # the key is still asked of ORG-0001, whose questionnaire no capture of that unit answered: an open question, mapped
    [rounding] = [b for b in _tasks(text).values() if "**Key:** rate|rounding," in b]
    assert "- [ ] [KQ-" in rounding and "owner unit ORG-0001" in rounding and "**Code:** code/quote.py" in rounding


def _probe_copy(td: str) -> tuple[Path, Path]:
    inst = Path(td) / "inst"
    shutil.copytree(PROBE, inst)
    return inst, inst / "subjects" / "knowledge_probe"


def test_an_open_nobody_knows_is_said_as_such_and_a_question_keeps_its_number_once_answered():
    with tempfile.TemporaryDirectory() as td:
        inst, subject = _probe_copy(td)
        before = _tasks(_probe(inst, subject)["files"][B])
        [asked] = [t for t, b in before.items() if "**Key:** quote|insurance," in b]
        (subject / "captures" / "reviews" / "2026-11-08-employee-3.toml").unlink()   # the close goes: the gap is open again
        cap = subject / "captures" / "2026-11-09-ORG-0002-employee-2.toml"
        cap.write_text('format = 1\n[capture]\nsubject = "knowledge_probe"\nscenario = "S0"\ntask = "codegen"\nowner = "ORG-0002"\n'
                       'from = "employee-2"\non = 2026-11-09\nrecord = "captures/2026-11-09-ORG-0002-employee-2.toml"\n'
                       '[[answer]]\nkey = "quote|insurance"\nvalue = "none: the shipper insures"\nnote = "agreed with sales in 2025"\n', encoding="utf-8")
        rep = _probe(inst, subject)
        after = _tasks(rep["files"][B])
        [rounding] = [b for b in after.values() if "- [ ] [KA-" in b and "**Key:** rate|rounding," in b]
        assert "**Hint:** employee-1 said on 2026-11-05 that nobody knows this." in rounding
        assert "**Note:** the rule is not written down anywhere I know of" in rounding
        assert rep["left"] == {"rejected": 1, "closed": 0}
        assert asked not in after and asked.replace("KQ-", "KA-") in after   # answered since asked: the same number
        answered = after[asked.replace("KQ-", "KA-")]
        assert "employee-2 answered on 2026-11-09 (proposed until reviewed): none: the shipper insures" in answered
        assert "**Note:** agreed with sales in 2025" in answered


def test_a_value_of_several_lines_or_with_markup_is_kept_verbatim_in_a_fenced_block():
    value = 'first line\n<a id="demo"></a> second, with [a link](#demo)\n```\nthird'
    with tempfile.TemporaryDirectory() as td:
        inst, subject = _probe_copy(td)
        cap = subject / "captures" / "2026-11-09-ORG-0002-employee-2.toml"
        cap.write_text('format = 1\n[capture]\nsubject = "knowledge_probe"\nowner = "ORG-0002"\nfrom = "employee-2"\non = 2026-11-09\n'
                       f'[[answer]]\nkey = "quote|insurance"\nvalue = {json.dumps(value)}\nnote = ""\n', encoding="utf-8")
        rep = _probe(inst, subject)
        [block] = [b for b in _tasks(rep["files"][B]).values() if "- [ ] [KA-" in b and "**Key:** quote|insurance," in b]
        want = ["  - **Hint:** employee-2 answered on 2026-11-09 (proposed until reviewed):", "    ~~~text"] \
            + [f"    {line}" for line in value.splitlines()] + ["    ~~~"]
        assert "\n".join(want) in block, block
        cap.write_text(cap.read_text(encoding="utf-8").replace(json.dumps(value), json.dumps(value + "\n~~~")), encoding="utf-8")
        rep = _probe(inst, subject)   # both fence markers at a line's start: not written, and said
        assert [u["key"] for u in rep["unwritten"]] == ["quote|insurance"]
        assert "- not written: quote|insurance (knowledge_probe)" in rep["files"][B]
        assert "third" not in rep["files"][B]


def test_a_run_writes_its_two_files_and_nothing_else_and_check_writes_nothing():
    with tempfile.TemporaryDirectory() as td:
        inst, subject = _probe_copy(td)
        before = _tree(inst)
        with _Env(subject, inst), contextlib.redirect_stdout(io.StringIO()):
            assert editor_tasks.main(["--check"]) == 1   # nothing written yet: both missing
            assert _tree(inst) == before
            assert editor_tasks.main([]) == 0
            after = _tree(inst)
            assert {k: v for k, v in after.items() if k not in (B, P)} == before and {B, P} <= set(after)
            assert editor_tasks.main(["--check"]) == 0 and _tree(inst) == after
            (inst / B).write_text((inst / B).read_text(encoding="utf-8") + "- [ ] a line added by hand\n", encoding="utf-8")
            edited = _tree(inst)
            assert editor_tasks.main(["--check"]) == 1 and _tree(inst) == edited
            assert editor_tasks.main([]) == 0 and _tree(inst) == after   # still this tool's file: rewritten


def test_a_file_this_tool_did_not_write_is_never_overwritten():
    for name, text in ((B, "# My own notes\n"), (P, json.dumps({"version": 1, "backlog": "my-tasks.md", "topics": []}))):
        with tempfile.TemporaryDirectory() as td:
            inst, subject = _probe_copy(td)
            (inst / name).parent.mkdir(parents=True, exist_ok=True)
            (inst / name).write_text(text, encoding="utf-8")
            before = _tree(inst)
            try:
                editor_tasks.write(_probe(inst, subject), inst)
            except editor_tasks.CannotRun as e:
                assert "not overwritten" in str(e), e
            else:
                raise AssertionError(f"{name}: overwritten")
            assert _tree(inst) == before


def test_the_command_exits_2_in_one_line_when_it_cannot_run():
    with tempfile.TemporaryDirectory() as td:
        env = {k: v for k, v in os.environ.items() if k not in ("KG_INSTANCE", "KG_SUBJECTS")}
        for args, want in (([], "no instance configured"), (["--instance", td], "questions.toml"),
                           (["--instance", str(PROBE), "--out", td], "--code-prefix"),
                           (["--instance", str(PROBE), "--project", "../x.json"], "--project")):
            p = subprocess.run([sys.executable, str(ROOT / "tools" / "editor_tasks.py"), *args], env=env, cwd=ROOT,
                               capture_output=True, text=True, timeout=120)
            assert p.returncode == 2 and p.stderr.startswith("editor_tasks: cannot run: ") and want in p.stderr, (args, p.stdout, p.stderr)
            assert len(p.stderr.strip().splitlines()) == 1 and list(Path(td).iterdir()) == []


def test_an_output_over_what_the_extension_reads_is_refused():
    old = editor_tasks.MAX_TOPICS
    editor_tasks.MAX_TOPICS = 4
    try:
        _jef()
    except editor_tasks.CannotRun as e:
        assert "5 task-to-file mappings, over the 4 the extension reads" in str(e), e
    else:
        raise AssertionError("five mappings passed a limit of four")
    finally:
        editor_tasks.MAX_TOPICS = old


def test_a_task_number_follows_the_subject_and_key_alone():
    pairs = [("s", f"k{i}|a") for i in range(50)]
    one = editor_tasks.numbers(pairs)
    assert editor_tasks.numbers(list(reversed(pairs)) + pairs[:5]) == one
    assert len(set(one.values())) == 50 and all(len(n) == 8 and n.isdigit() for n in one.values())
    assert editor_tasks.numbers(pairs[:1]) == {pairs[0]: one[pairs[0]]}   # alone or among others, the same number
    old = editor_tasks._number
    editor_tasks._number = lambda subject, key: 99_999_999   # every pair collides: told apart in sorted order, wrapping
    try:
        assert editor_tasks.numbers([("s", "b"), ("s", "a"), ("s", "c")]) == {("s", "a"): "99999999", ("s", "b"): "00000000", ("s", "c"): "00000001"}
    finally:
        editor_tasks._number = old
