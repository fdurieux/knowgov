"""Open questions and captured answers as tasks an editor shows beside the code (task-0377): a task file and a
project file for the maintainer's private VS Code guidance extension, written from an instance's files.

    python tools/editor_tasks.py [--instance DIR] [--out DIR] [--backlog REL] [--project REL] [--code-prefix P]
                                 [--place-by headers,evidence] [--min-cites N] [--owner UNIT]
                                 [--extension 0.4|0.5] [--check]

The extension reads two files in the folder a developer opens: a Markdown task file, one checklist item per task
with indented guidance under it, and a JSON project file naming that task file and, per task, the code file it
belongs to. It then marks the file in the editor and shows the task's guidance there. This tool writes both from
what knowgov already holds, so a question appears while a person is in the code it concerns, and so does what a
colleague answered. It needs no change to the extension and it is not a route to answer: an answer still goes
through the instance's form (``harness/questions.py link``) and ``capture.py ingest``.

What it reads, all files, never a store and never the network:

- the instance's ``questions.toml`` and the questionnaires under its ``[questions] dir`` (``harness/questions.py``),
  each item open unless a capture answered it since the questionnaire was generated (``pending_questions``' rule);
- each served subject's captures and their reviews (``KG_SUBJECTS``, as the MCP reader resolves it);
- the instance's ``code_map.toml`` for the code root and what counts as code, and each code file's header
  citation (``harness/citation.py``, ``knowgov-keys:``).

What it writes: the two files, under ``--out`` (default: the instance), and nothing else. It never writes a
capture, a review, a questionnaire, the register or a store.

One task per subject and key, of one of two kinds:

- an open question (``KQ-<n>``): the key, who is asked (owner unit, scenario, questionnaire), the question, what
  the store held when it was asked, the question's evidence file when the instance generated one, and the link to
  answer it: the instance's form prefilled, one URL per verdict, each the one ``harness/questions.py link``
  computes (``answer_link``), the statement left for the person to write. ``--owner`` keeps one unit's questionnaires;
- a captured answer (``KA-<n>``): the key and each answer verbatim with its handle and date, its note, its capture
  file, and its standing by the reviews on file: proposed until reviewed, or approved, by whom and when. A rejected
  answer and a "nobody knows" whose gap a review closed are left out and counted; "nobody knows" is said as such.
  A handle is written as its capture names it: whether it is issued is ``capture.py ingest``'s check, not this tool's.

``<n>`` is eight digits from the subject and the key, so a task keeps its number from run to run and a question
that gets answered keeps it under the other prefix. A task is mapped, at file level, to every code file whose
header cites its key. A key no file cites is written as a task with no mapping and listed in the task file's
summary and on stdout: never placed on a file by guess.

Where the code cannot carry a header (generated, frozen or another party's), ``--place-by headers,evidence`` also
places a task on each code file its key's evidence file names ``--min-cites`` times or more (default 1). A file is
named by a path token, never by free text (``named``): its path under the code root, a longer path ending in it,
or a trailing part of it that only one code file has. Only files under the code map's root and in its ``include``
count. Each placement then says what made it, the header or the evidence with its count, and the summary counts
both. The default, ``headers``, places by header alone and writes what it wrote before the option existed.

Paths in the project file are relative to ``--out``, the folder the developer opens. When the code root lies
outside ``--out``, ``--code-prefix`` names it as that folder sees it (``.`` when the folder is the code root).

Deterministic: the same files give the same bytes; no date and no clock is read. ``--check`` writes nothing and
compares: exit 0 when both files are as this run would write them, exit 1 naming each that differs or is missing.
The extension refuses a file over its bounds whole, and the bounds moved with its version, so the output is
written for one: ``--extension 0.5`` (the default) allows 2,000 tasks, 2,000 task-to-file mappings, a task file
of 512 KiB and a project file of 512 KiB; ``--extension 0.4`` allows 200 mappings and a project file of 64 KiB,
the rest the same. An output over a bound is refused, exit 2, naming each bound passed.

A task file this tool did not write is never overwritten (its first line is the marker). Exit 2: cannot run (no
instance, no ``questions.toml``, a file that does not parse, an output over what the extension reads).
Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import tomllib
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "harness"))

MARK = "<!-- generated by knowgov tools/editor_tasks.py from the instance's questions and captures: regenerate, never edit -->"
BACKLOG = "knowledge-tasks.md"
PROJECT = "editor/project.json"
QUESTIONS, ANSWERS = "Open questions", "Captured answers"
SOURCES = ("headers", "evidence")   # what may place a task on a code file; --place-by
PATH_TOKEN = re.compile(r"[A-Za-z0-9_.~+/-]+")
# What the extension reads, by its version (--extension): tasks, task-to-file mappings, bytes of task file, bytes of
# project file. It refuses a file over one of these whole, so an output over one is refused here.
LIMITS = {"0.4": (2000, 200, 512 * 1024, 64 * 1024),
          "0.5": (2000, 2000, 512 * 1024, 512 * 1024)}
EXTENSION = "0.5"


class CannotRun(Exception):
    pass


class _AnyApp(dict):
    """Which application a path belongs to is ``tools/check_instance.py``'s to hold; this tool reads the code map's
    root, its include globs and its files, so every APP id passes."""

    def __contains__(self, key) -> bool:
        return True


def _iso(v) -> str:
    return v.isoformat() if isinstance(v, dt.date) else str(v or "")


def _number(subject: str, key: str) -> int:
    return int(hashlib.sha256(f"{subject}\n{key}".encode("utf-8")).hexdigest()[:12], 16) % 10 ** 8


def numbers(pairs: list[tuple[str, str]]) -> dict[tuple[str, str], str]:
    """Eight digits per (subject, key), from their hash; two that collide are told apart in sorted order by the
    next free number, so the result depends on the set alone."""
    out, used = {}, set()
    for pair in sorted(set(pairs)):
        n = _number(*pair)
        while n in used:
            n = (n + 1) % 10 ** 8
        used.add(n)
        out[pair] = f"{n:08d}"
    return out


# ---- what the instance holds


def _read_toml(p: Path, kind: str) -> dict:
    import formats
    try:
        doc = tomllib.loads(p.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        raise CannotRun(f"{p}: does not parse: {e}") from None
    formats.version(doc, p.as_posix(), kind)
    return doc


def _rel(p: Path, base: Path) -> str | None:
    p, base = p.resolve(), base.resolve()
    return p.relative_to(base).as_posix() if p.is_relative_to(base) else None


def _reviews(subject) -> tuple[dict[str, dict], set[str]]:
    """The reviews on file: each ruled statement's latest ruling (a later review is a change of mind, so it wins)
    and the captured gaps a review closed."""
    import formats
    rulings: dict[str, dict] = {}
    closed: set[str] = set()
    rdir = subject.capture_dir / "reviews"
    for p in sorted(rdir.glob("*.toml")) if rdir.is_dir() else []:
        rv = _read_toml(p, formats.REVIEW)
        head = rv.get("review", {})
        said = {"by": str(head.get("by", "")), "on": _iso(head.get("on"))}
        rulings |= {str(ru.get("assertion", "")): {"outcome": ru["outcome"], **said}
                    for ru in rv.get("ruling", []) if ru.get("outcome") in ("approved", "rejected")}
        closed |= {str(c.get("gap", "")) for c in rv.get("closes", [])}
    return rulings, closed


def _capture_rows(p: Path, c: dict, rulings: dict, closed: set[str]) -> list[tuple[dict, dict | None, str | None]]:
    """One capture's answers then its nobody-knows: (the row, its ruling, why it is left out or None)."""
    rows = []
    for i, a in enumerate(c.get("answer", []), 1):
        ruling = rulings.get(f"A:cap:{p.stem}:{i}@capture")
        rows.append((a, ruling, "rejected" if ruling and ruling["outcome"] == "rejected" else None))
    for i, u in enumerate(c.get("unknown", []), 1):
        rows.append(({**u, "nobody": True}, None, "closed" if f"gap:declared:capture:{p.stem}:{i}" in closed else None))
    return rows


def captured(subject, inst: Path) -> tuple[dict[str, list[dict]], dict[str, int]]:
    """A subject's captured answers by key, in file then item order, each with its standing by the reviews on file,
    and the counts of what is left out: rejected answers, and nobody-knows whose gap a review closed."""
    import formats
    import key_rule
    rulings, closed = _reviews(subject)
    by_key: dict[str, list[dict]] = {}
    left = {"rejected": 0, "closed": 0}
    for p in sorted(subject.capture_dir.glob("*.toml")) if subject.capture_dir.is_dir() else []:
        c = _read_toml(p, formats.CAPTURE)
        cap = c.get("capture", {})
        record = _rel(p, inst) or f"{subject.id}: {str(cap.get('record') or p.name)}"
        for row, ruling, out in _capture_rows(p, c, rulings, closed):
            key = key_rule.normalise(str(row.get("key", "")))
            if out:
                left[out] += 1
            elif key:
                nobody = bool(row.get("nobody"))
                by_key.setdefault(key, []).append(
                    {"from": str(cap.get("from", "")), "on": _iso(cap.get("on")), "record": record, "nobody": nobody,
                     "value": "" if nobody else str(row.get("value", "")), "note": str(row.get("note", "")), "ruling": ruling})
    return by_key, left


def asked(cfg: dict, served: dict, owner: str | None = None) -> tuple[dict[tuple[str, str], list[dict]], list[dict]]:
    """The open items by (subject, key): every questionnaire item no capture answered since it was generated, under
    ``harness/questions.py``'s own rule, with the questionnaires skipped and why. ``owner`` keeps one unit's questionnaires."""
    import questions
    from subject import Subject
    qns, skipped = questions.questionnaires(cfg)
    caps: dict[str, list[dict]] = {}
    out: dict[tuple[str, str], list[dict]] = {}
    for qn in qns:
        sid = str(qn["q"]["subject"])
        if owner is not None and str(qn["q"]["owner"]) != owner:
            continue
        if sid not in served:
            skipped.append({"file": qn["file"], "why": f"subject {sid} is not under KG_SUBJECTS, so its captures are not read"})
            continue
        if sid not in caps:
            caps[sid] = questions._captures(Subject(served[sid]["root"]).capture_dir)
        route = "review-due" if qn["q"].get("route") == "review-due" else "owner"
        for it in qn["items"]:
            item = questions._item(cfg, qn, route, it)
            if questions._answered(caps[sid], qn["q"], route, item["key"]) is None:
                out.setdefault((sid, item["key"]), []).append(item)
    return out, sorted(skipped, key=lambda x: x["file"])


def cited(inst: Path) -> dict:
    """What the code map gives: ``by_key``, key -> the code files whose header cites it (paths under the code map's
    root); ``files``, every code file under the root; ``root``, relative to the instance or absolute, None with no
    code map; ``notes``, what could not be read. No code map: no file, and the note says so."""
    import citation
    import code_map
    errors: list[str] = []
    rep = code_map.code_map(inst, _AnyApp(), errors)
    if rep is None:
        return {"by_key": {}, "files": [], "root": None,
                "notes": [f"{code_map.CODE_MAP}: none in the instance, so no key is mapped to a code file"]}
    if rep["root"] is None:
        raise CannotRun("; ".join(errors))
    root = (inst / rep["root"]).resolve()
    if not root.is_dir():
        raise CannotRun("; ".join(errors) or f"{code_map.CODE_MAP}: root {rep['root']}: not a directory")
    notes = []
    files = sorted({f for r in rep["rows"] for f in r["files"]} | set(rep["unmapped"]))
    by_key: dict[str, list[str]] = {}
    for rel in files:
        try:
            keys = citation.read(root / rel)
        except citation.Malformed as e:
            notes.append(f"{rel}: its citation is malformed ({e}); it maps no task")
            continue
        for k in keys or []:
            by_key.setdefault(k, []).append(rel)
    return {"by_key": by_key, "files": files, "root": rep["root"], "notes": notes}


def named(text: str, files: list[str]) -> dict[str, int]:
    """How many times a text names each code file, by path token and never by free text. A token is a run of path
    characters; it names a file when it is the file's path under the code root or a longer path ending in it (a
    link to the file, a path from a parent folder), or when it is a trailing part of that path, cut at a '/', that
    belongs to one code file only (``old/tables.py`` or ``tables.py`` for ``legacy/old/tables.py``). A name two code files share names
    neither. Case is kept: a path is matched as written."""
    longest = sorted(files, key=lambda f: (-len(f), f))
    tails: dict[str, set[str]] = {}
    for f in files:
        parts = f.split("/")
        for i in range(1, len(parts)):
            tails.setdefault("/".join(parts[i:]), set()).add(f)
    counts: dict[str, int] = {}
    for token in PATH_TOKEN.findall(text):
        token = token.rstrip(".")
        while token.startswith("./"):
            token = token[2:]
        hit = next((f for f in longest if token == f or token.endswith("/" + f)), None)
        if hit is None and len(tails.get(token, ())) == 1:
            [hit] = tails[token]
        if hit is not None:
            counts[hit] = counts.get(hit, 0) + 1
    return counts


def placements(cfg: dict, code: dict, pairs: list[tuple[str, str]], place_by: tuple[str, ...], min_cites: int) -> dict:
    """(subject, key) -> its code files in path order, each with what placed it: ``header`` (the file's header cites
    the key) and ``evidence`` (how many times the key's evidence file names the file, when that is ``min_cites`` or
    more, else 0). A source ``place_by`` does not name places nothing."""
    import questions
    out = {}
    for sid, key in pairs:
        heads = set(code["by_key"].get(key, [])) if "headers" in place_by else set()
        cites: dict[str, int] = {}
        ev = questions.evidence_file(cfg, sid, key)
        if "evidence" in place_by and code["files"] and ev.is_file():
            cites = {f: n for f, n in named(ev.read_text(encoding="utf-8", errors="replace"), code["files"]).items() if n >= min_cites}
        out[sid, key] = [{"file": f, "header": f in heads, "evidence": cites.get(f, 0)} for f in sorted(heads | set(cites))]
    return out


def answer_links(cfg: dict, served: dict, open_items: dict, instance: str) -> list[str]:
    """Each open item gains ``links``: the answer form's URL per verdict, as ``harness/questions.py link`` computes it
    (``answer_link``), the statement left to the person. An item no link can be computed for gains none; why is returned."""
    import questions
    from subject import Subject
    notes: list[str] = []
    subjects = {sid: Subject(served[sid]["root"]) for sid in sorted({sid for sid, _ in open_items})}
    for (sid, key), items in sorted(open_items.items()):
        for it in items:
            it["links"] = []
            try:
                for verdict in questions.VERDICTS:
                    got = questions.link(key, verdict, "", subjects[sid], instance, scenario=it["scenario"] or None, owner=it["owner"])
                    it["links"].append((got["verdict_label"], got["url"]))
            except questions.QuestionsError as e:
                it["links"] = []
                why = f"no answer link: {e}"
                if why not in notes:
                    notes.append(why)
    return notes


# ---- the two files


def _fence(text: str) -> str | None:
    starts = {line.lstrip()[:3] for line in text.splitlines()}
    return "```" if "```" not in starts else "~~~" if "~~~" not in starts else None


def _entry(label: str, lead: str, text: str) -> list[str] | None:
    """One guidance entry, the text verbatim: on the entry's line when it is one plain line, else in a fenced block
    under it, where the extension's reader takes no anchor or link from it. None when no fence can hold it."""
    plain = "\n" not in text and "\r" not in text and "<a" not in text.lower() and "](#" not in text and "<!--" not in text
    head = f"  - **{label}:** {lead}".rstrip()
    if plain:
        return [f"{head} {text}".rstrip() if lead else f"  - **{label}:** {text}".rstrip()]
    fence = _fence(text)
    if fence is None:
        return None
    return [head if lead else f"  - **{label}:**", f"    {fence}text"] + [f"    {line}".rstrip() for line in text.splitlines()] + [f"    {fence}"]


def _standing(a: dict) -> str:
    r = a["ruling"]
    return f"approved by {r['by']} on {r['on']}" if r else "proposed until reviewed"


def _question_task(tid: str, sid: str, key: str, items: list[dict], code: str) -> list[str] | None:
    lines = [f"- [ ] [{tid}] {key}: an open question ({sid})", f"  - **Key:** {key}, subject {sid}"]
    for it in items:
        lines.append(f"  - **Asked of:** owner unit {it['owner']}" + (f", scenario {it['scenario']}" if it["scenario"] else "")
                     + (f", level {it['level']}" if it.get("level") else "") + f", in {it['questionnaire']} ({it['generated_on']})")
    parts = [("Hint", "", q) for q in dict.fromkeys(it["question"] for it in items if it["question"])]
    parts += [("Held when asked", "", k) for k in dict.fromkeys(k for it in items for k in it["known"])]
    parts += [("Declared gap", "", g) for g in dict.fromkeys(g for it in items for g in it["declared_gaps"])]
    for label, lead, text in parts:
        got = _entry(label, lead, text)
        if got is None:
            return None
        lines += got
    for it in items:
        to = f" for {it['owner']}" if len(items) > 1 else ""
        lines += [f"  - **Answer{to} ({label}):** {url}" for label, url in it.get("links", [])]
    return lines + [code]


def _answer_task(tid: str, sid: str, key: str, answers: list[dict], code: str) -> list[str] | None:
    lines = [f"- [ ] [{tid}] {key}: a captured answer ({sid})", f"  - **Key:** {key}, subject {sid}"]
    for a in answers:
        if a["nobody"]:
            lines.append(f"  - **Hint:** {a['from']} said on {a['on']} that nobody knows this.")
        else:
            got = _entry("Hint", f"{a['from']} answered on {a['on']} ({_standing(a)}):", a["value"])
            if got is None:
                return None
            lines += got
        if a["note"]:
            got = _entry("Note", "", a["note"])
            if got is None:
                return None
            lines += got
        lines.append(f"  - **Record:** {a['record']}")
    return lines + [code]


def _under_out(name: str, rel: str) -> None:
    p = PurePosixPath(rel)
    if not rel or "\\" in rel or p.is_absolute() or ".." in p.parts or "." in p.parts:
        raise CannotRun(f"{name} {rel!r}: a '/'-separated path under --out, without '.' or '..'")


def _prefix(inst: Path, code_root: str | None, out: Path, code_prefix: str | None) -> str:
    """What goes before a path under the code root to make it a path under --out."""
    if code_root is None:
        return ""
    root = (inst / code_root).resolve()
    prefix = code_prefix if code_prefix is not None else _rel(root, out)
    if prefix is None:
        raise CannotRun(f"the code root {root} lies outside --out {out}: name it as the opened folder sees it with "
                        "--code-prefix ('.' when that folder is the code root)")
    return "" if prefix in (".", "") else prefix.strip("/") + "/"


def _answers(served: dict, inst: Path) -> tuple[dict[tuple[str, str], list[dict]], dict[str, int]]:
    from subject import Subject
    answers: dict[tuple[str, str], list[dict]] = {}
    left = {"rejected": 0, "closed": 0}
    for sid in sorted(served):
        got, n = captured(Subject(served[sid]["root"]), inst)
        answers |= {(sid, k): v for k, v in got.items()}
        left = {k: left[k] + n[k] for k in left}
    return answers, left


def _code_line(placed: list[dict], prefix: str, by_evidence: bool) -> str:
    """The task's Code entry: its files, and, when evidence may place a task, what placed each."""
    if not placed:
        return "  - **Code:** " + ("on no code file" if by_evidence else "cited in no code file")
    if not by_evidence:
        return "  - **Code:** " + ", ".join(prefix + p["file"] for p in placed)
    said = []
    for p in placed:
        why = ["header"] if p["header"] else []
        why += [f"evidence, named {p['evidence']} time{'s' if p['evidence'] != 1 else ''}"] if p["evidence"] else []
        said.append(f"{prefix}{p['file']} ({'; '.join(why)})")
    return "  - **Code:** " + ", ".join(said)


def _tasks(cfg: dict, kinds: tuple, num: dict, placed: dict, prefix: str, by_evidence: bool) -> dict:
    """Every task's lines by section, the project file's topics, and the tasks on no file or not written."""
    import questions
    got = {"sections": {}, "topics": [], "uncited": [], "unwritten": [], "by_header": 0, "by_evidence": 0}
    for kind, section, source, make in kinds:
        tasks = got["sections"].setdefault(section, [])
        for sid, key in sorted(source):
            tid = f"{kind}-{num[sid, key]}"
            on = placed[sid, key]
            lines = make(tid, sid, key, source[sid, key], _code_line(on, prefix, by_evidence))
            if lines is None:
                got["unwritten"].append({"task": tid, "key": key, "subject": sid, "why": "its text holds both fence markers at a line's start"})
                continue
            ev = questions.evidence_file(cfg, sid, key)
            if ev.is_file():
                lines.insert(-1, f"  - **Evidence:** {ev.relative_to(cfg['instance']).as_posix()}")
            tasks.append(lines)
            got["topics"] += [{"task": tid, "file": prefix + p["file"], "symbols": [], "skills": []} for p in on]
            got["by_header"] += any(p["header"] for p in on)
            got["by_evidence"] += any(p["evidence"] for p in on)
            if not on:
                got["uncited"].append({"task": tid, "key": key, "subject": sid})
    return got


def _backlog_text(got: dict, left: dict, min_cites: int | None) -> str:
    """The task file. ``min_cites`` is the evidence threshold when evidence may place a task, else None."""
    n = {title: len(tasks) for title, tasks in got["sections"].items()}
    where = "whose header cites its key." if min_cites is None else \
        f"whose header cites its key or that its evidence names {min_cites} time{'s' if min_cites != 1 else ''} or more."
    none = "cited in no code file, so on none" if min_cites is None else "cited by no header and named too seldom by its evidence, so on none"
    text = [MARK, "# Knowledge tasks", "",
            f"Open questions and captured answers from knowgov, each on the code file {where}",
            "Paths under Evidence, Record and Asked of are relative to the instance. An answer is given through the",
            "instance's answer form, never in this file: it is rewritten on every run.", ""]
    for title, tasks in got["sections"].items():
        text += [f"## {title}", ""] + ([line for t in tasks for line in t] if tasks else ["None."]) + [""]
    text += ["## Summary", "", f"- {n[QUESTIONS]} open question(s), {n[ANSWERS]} captured answer(s); "
             f"{sum(n.values()) - len(got['uncited'])} mapped to a code file"]
    text += [f"- placed by a header: {got['by_header']}; by the evidence: {got['by_evidence']}"] if min_cites is not None else []
    text += [f"- {none}: {u['key']} ({u['subject']}, {u['task']})" for u in got["uncited"]]
    text += [f"- left out: {left['rejected']} rejected answer(s), {left['closed']} nobody-knows closed by a review"]
    text += [f"- not written: {u['key']} ({u['subject']}): {u['why']}" for u in got["unwritten"]]
    return "\n".join(text) + "\n"


def _within_limits(n_tasks: int, n_topics: int, backlog_text: str, project_text: str, extension: str) -> None:
    if extension not in LIMITS:
        raise CannotRun(f"--extension {extension!r}: one of {', '.join(LIMITS)}")
    sizes = (n_tasks, n_topics, len(backlog_text.encode("utf-8")), len(project_text.encode("utf-8")))
    names = ("tasks", "task-to-file mappings", "bytes of task file", "bytes of project file")
    over = [f"{n} {what}, over the {limit} the extension's {extension} reads"
            for n, what, limit in zip(sizes, names, LIMITS[extension]) if n > limit]
    if over:
        newer = [v for v in LIMITS if v > extension and all(n <= limit for n, limit in zip(sizes, LIMITS[v]))]
        raise CannotRun("; ".join(over) + ": narrow with --owner, a higher --min-cites or KG_SUBJECTS"
                        + (f", or write for the extension's {newer[0]} with --extension {newer[0]}" if newer else ""))


def build(instance: str | None, out: Path, backlog: str, project: str, code_prefix: str | None,
          place_by: tuple[str, ...] = ("headers",), min_cites: int = 1, owner: str | None = None,
          extension: str = EXTENSION) -> dict:
    """The two files' text and the run's summary; nothing is written."""
    import questions
    import subject_ids
    try:
        cfg = questions.config(instance)
    except questions.QuestionsError as e:
        raise CannotRun(str(e)) from None
    inst = cfg["instance"]
    _under_out("--backlog", backlog)
    _under_out("--project", project)
    if not place_by or set(place_by) - set(SOURCES) or min_cites < 1:
        raise CannotRun(f"--place-by: one or more of {', '.join(SOURCES)}, comma-separated; --min-cites: 1 or more")
    served = {x["id"]: x for x in subject_ids.subjects()}
    open_items, skipped = asked(cfg, served, owner)
    answers, left = _answers(served, inst)
    code = cited(inst)
    notes = code["notes"] + answer_links(cfg, served, open_items, str(inst))
    by_evidence = "evidence" in place_by
    placed = placements(cfg, code, list(open_items) + list(answers), place_by, min_cites)
    kinds = (("KQ", QUESTIONS, open_items, _question_task), ("KA", ANSWERS, answers, _answer_task))
    got = _tasks(cfg, kinds, numbers(list(open_items) + list(answers)), placed, _prefix(inst, code["root"], out, code_prefix), by_evidence)
    n_q, n_a = len(got["sections"][QUESTIONS]), len(got["sections"][ANSWERS])
    backlog_text = _backlog_text(got, left, min_cites if by_evidence else None)
    project_text = json.dumps({"version": 1, "backlog": backlog, "topics": got["topics"]}, indent=2, ensure_ascii=False) + "\n"
    _within_limits(n_q + n_a, len(got["topics"]), backlog_text, project_text, extension)
    return {"files": {backlog: backlog_text, project: project_text}, "backlog": backlog, "project": project,
            "questions": n_q, "answers": n_a, "topics": len(got["topics"]), "code_files": len({t["file"] for t in got["topics"]}),
            "uncited": got["uncited"], "unwritten": got["unwritten"], "left": left, "skipped": skipped, "notes": notes,
            "placed": placed, "by": {"header": got["by_header"], "evidence": got["by_evidence"]} if by_evidence else None}


def render(rep: dict) -> str:
    lines = [f"{rep['questions']} open question(s) and {rep['answers']} captured answer(s): "
             f"{rep['questions'] + rep['answers'] - len(rep['uncited'])} mapped to {rep['code_files']} code file(s), "
             f"{len(rep['uncited'])} cited in no code file"]
    lines += [f"  placed by a header: {rep['by']['header']}; by the evidence: {rep['by']['evidence']}; {rep['topics']} task-to-file mapping(s)"] if rep["by"] else []
    lines += [f"  cited in no code file: {u['key']} ({u['subject']}, {u['task']})" for u in rep["uncited"]]
    lines += [f"  left out: {rep['left']['rejected']} rejected answer(s), {rep['left']['closed']} nobody-knows closed by a review"]
    lines += [f"  not written: {u['key']} ({u['subject']}): {u['why']}" for u in rep["unwritten"]]
    lines += [f"  skipped {s['file']}: {s['why']}" for s in rep["skipped"]]
    lines += [f"  note: {n}" for n in rep["notes"]]
    return "\n".join(lines)


def differing(rep: dict, out: Path) -> list[str]:
    """The output files that are missing or not as this run would write them."""
    bad = []
    for rel, text in rep["files"].items():
        p = out / rel
        if not p.is_file():
            bad.append(f"{rel}: missing")
        elif p.read_bytes() != text.encode("utf-8"):
            bad.append(f"{rel}: differs from what this run would write")
    return bad


def write(rep: dict, out: Path) -> None:
    """Both files, after checking that neither replaces something this tool did not write."""
    b, p = out / rep["backlog"], out / rep["project"]
    if b.exists() and not (b.is_file() and b.read_text(encoding="utf-8", errors="replace").startswith(MARK)):
        raise CannotRun(f"{b}: exists and was not written by this tool (its first line is not the marker); not overwritten")
    if p.exists():
        try:
            names = json.loads(p.read_text(encoding="utf-8")).get("backlog")
        except (OSError, ValueError, AttributeError):
            names = None
        if names != rep["backlog"]:
            raise CannotRun(f"{p}: exists and does not name {rep['backlog']} as its task file; not overwritten")
    for rel, text in rep["files"].items():
        f = out / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(text.encode("utf-8"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="editor_tasks.py", description=__doc__.splitlines()[0])
    ap.add_argument("--instance", help="the instance whose questions, captures and code are read (default: KG_INSTANCE)")
    ap.add_argument("--out", type=Path, help="the folder a developer opens in the editor (default: the instance)")
    ap.add_argument("--backlog", default=BACKLOG, help=f"the task file, relative to --out (default {BACKLOG})")
    ap.add_argument("--project", default=PROJECT, help=f"the project file, relative to --out (default {PROJECT}); "
                    "the extension's own location for it is the instance's to name")
    ap.add_argument("--code-prefix", help="the code map's root as the opened folder sees it, when it lies outside --out")
    ap.add_argument("--place-by", default="headers", help="what may place a task on a code file, comma-separated: headers "
                    "(a file's knowgov-keys header cites the key) and evidence (the key's evidence file names the file); default headers")
    ap.add_argument("--min-cites", type=int, default=1, help="with evidence: how many times the evidence must name a file (default 1)")
    ap.add_argument("--owner", help="only the questionnaires of this owner unit")
    ap.add_argument("--extension", choices=sorted(LIMITS), default=EXTENSION, help="the extension's version the files are written "
                    f"for, which sets how large they may be (default {EXTENSION})")
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 when a file differs or is missing")
    a = ap.parse_args(argv)
    instance = a.instance or os.environ.get("KG_INSTANCE")
    if not instance:
        raise CannotRun("no instance configured (KG_INSTANCE or --instance)")
    out = (a.out or Path(instance)).resolve()
    place_by = tuple(s.strip() for s in a.place_by.split(",") if s.strip())
    rep = build(instance, out, a.backlog, a.project, a.code_prefix, place_by, a.min_cites, a.owner, a.extension)
    print(render(rep))
    if a.check:
        bad = differing(rep, out)
        for line in bad:
            print(f"  {line}")
        print("check: " + ("the files differ; run without --check to rewrite them" if bad else "both files are current"))
        return 1 if bad else 0
    write(rep, out)
    print(f"wrote {rep['backlog']} and {rep['project']} under {out}")
    return 0


if __name__ == "__main__":
    import cli_exit
    sys.exit(cli_exit.run(main, "editor_tasks"))
