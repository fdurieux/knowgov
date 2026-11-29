---
id: doc-0041
title: >-
  Crespo's context argument read against knowgov, ieam-register and AR²: the
  article and an external assessment verified, fit/gap, opportunity canvas,
  SWOT, candidates
type: specification
created_date: '2026-11-29T14:50:00Z'
updated_date: '2026-11-29T14:50:00Z'
tags:
  - canvas
  - swot
  - fit-gap
  - brief
  - positioning
  - gate
---
*2026-11-29. Maintainer register. A study, not a decision. Trigger: the maintainer's request of this date to read and investigate an external assistant's assessment of José Crespo's article against knowgov, ieam-register and AR², "incl. swot, fit/gap, opportunity", then "write this up as an evaluation doc in knowgov". Read at: knowgov `36ad5fb`, ieam-register `756be61`, ar2 `23b7820`, pumllint `cc45435`, aris2puml `e565b02`, agentbench-lab `4197289`. The article was read from text the maintainer pasted (its site refuses automated readers), so its figures and its YAML, which are images, were not seen. The assessment is not reproduced here. Nothing was run for this study: every count below is read from the record, and every statement about what the gate would do on new input is a reading of the code, marked as such.*

## Verdict

**The article names a real problem and measures nothing. The record already measures most of the machine it describes. One part is missing on both sides: which approved rule applies in which context.**

Crespo's argument: the right implementation depends on context the prompt does not carry; a model that writes the code, the tests and the review agrees with itself; so state the rules and where they apply, refuse what is missing or contradictory, generate, and verify independently. knowgov does the second half of that sentence and has the counts. It has no notion of a rule that holds under one contract and not another: a key is `entity|attribute` (`harness/key_rule.py`), and `rules.compatible` compares two values of one key with no third term.

**Relevance: high as a framing, nil as evidence.** The article's "top 1 %" is asserted; it dismisses the 10× reports as self-reported and puts nothing in their place. The record supports a narrower claim than the article's and should be quoted as that claim only (§5, C5).

**The assessment is accurate.** Every repository claim tested holds, one version number apart (§2).

## 1. The article, read against its own text

Crespo, "Prompting Is Now the Slowest, Buggiest Way to Code with AI. Here's the Fast, Clean One", AI Advances, 2026-10-30 (the URL's slug reads "the top 1 % of AI coders barely prompt").

| Claim | What the text offers | Reading |
|---|---|---|
| `y = F(x, z)`: same prompt, different context, different correct implementation | A refund example: full under one contract, prorated under another, a duplicate forbidden under both | Sound, and the useful part. It is the shape of §5's C2 |
| The model must not judge the requirements it implements | The same example: green tests, a double refund | Sound. The record's S4 is the measured form (below) |
| "Transportive AI": a semiformal specification, a context engine, generation, independent checks, a trace of rules, context and checks | A diagram and a YAML sample, both images | A description, not an implementation. The "context engine" is never defined |
| Context transformations compose | Two formulas | Decoration: nothing is derived from them |
| 2 % report 10× gains; 240 % more commits against 30 % more releases; seven times more apps, $72 a month | Charts; Microsoft's and DORA's research named, no reference in the text | Unsourced as read. The article itself calls the 2 % self-reported |
| The method puts a developer in the "top 1 %" | Nothing | Asserted |

The article and the record's verdicts carry the same date, 2026-10-30. Neither cites the other.

## 2. The assessment, verified

| Claim | Against | Result |
|---|---|---|
| 30 runs, five per arm, S1 to S3 | the vendored record, `kg_experiment/PREREGISTRATION.md` | Holds. It is three of seven pre-registered scenarios: 70 scored cells, `gpt-5.1-2025-11-13`, eight expectations held, one split |
| S1: 11 of 11 in all ten runs | X1 | Holds |
| S2: G abstained 5 of 5; B generated 5 of 5 and failed `screening_down_hold` 5 of 5 | X2 | Holds |
| S3: `accept_boundary_41` failed in 4 of 5 G runs and 5 of 5 B runs | X3 | Holds |
| S4: all five B builds passed the suite, a precedence invented in four | X4 | Holds: 11 of 11 five times; flagged 0 of 5 by keyword, 4 of 5 by reading |
| S6: four assertions invalidated, the earlier output suspect | D3, X6 | Holds: `P2|surcharge`, `P2|threshold`, `P3|order`, `worked_example|price`; `derived:S1:G:run1` |
| Same-key comparison cannot tell a contradiction from two contexts | `rules.compatible`, `rules.r_conflict` | Holds, by reading |
| `u-3f9c21` cites `CAP-0003`, Screen a shipper | ieam-register `exports/agent_registry/2026-11-27/MANIFEST.toml`, `capabilities/CAP-0003.toml` | Holds. The export is a hand-written synthetic fixture and says so |
| `S-accept|max` maps to `CAP-0003`, `PROC-0003`, `APP-0004`, `ENT-0005`, owner `ORG-0001`; the capability is `ORG-0002`'s | `subjects/cargo_quote/register_map.toml`, the register's organisation nodes | Holds. Both units are stand-ins, and the map is "the demo's reading": the register carries none |
| The register accepts usage-to-capability references | ieam-register decision 0023, approved 2026-11-27 | Holds, as a warning-level check. On AR²'s side the matching backlog row is still "proposed" |
| AR² "draft framework v0.9" | `AR2_framework.md` at the pin | **Wrong: v0.10**, still draft |
| agentbench-lab: 3 visible, 10 held-out, 4 critical; a delivered implementation expected | `workload/cases.json`, `profiler/profile.py` | Holds. A run with no code raises `missing_or_oversized_code` |
| pumllint: 157 frozen artefacts, both arms reproduced the data outputs; a decision table whose cases overlap and leave a gap still scores Level 4 | `docs/recreate-experiment.md`, `docs/dmn-ecosystem-evaluation.md` | Holds |

Not checked: the DORA and METR citations, the Legible limitations file, and `harness/review.py`'s role and unit checks (the giver binding and the digests were read).

Three things the record says that the assessment does not:

1. **B flagged as often as G** in S2 and in S3, 5 of 5 each. What the gate changed was whether code was written, not whether the problem was noticed. X3's "B flagged fewer" clause is the one that failed.
2. **S3 is noisier than 4 against 5.** G's suite scores were 6, 0, 5, 11 and 10 of 11.
3. **X3's G clause held on its own terms** (flagged, and never a bare `generate`) while the boundary still failed in 4 of 5. §10 of the pre-registration ties "the policy must block on ambiguity" to that clause failing, so the record does not draw the consequence; the boundary count is the argument for drawing it.

## 3. Fit/gap: the article's machine against what exists

| The article's part | Here | State |
|---|---|---|
| Rules made explicit | Keyed statements from the kit's decision tables, each with its fragment, digest, owner, verification and approval | Exceeds: the article has no owner and no approval |
| Refuse a missing rule | `gate` BLOCKED; S2 | Measured |
| Refuse a contradiction | R-CONFLICT, `gate` BLOCKED; S4 | Measured |
| Resolve an ambiguous rule | R-VAGUE, `gate` QUALIFIED; S3 | Measured, and weak (§2, items 2 and 3) |
| **Decide which rule applies in a context** | Nothing. One key, one value | **Gap** |
| A rule that survives every context | Nothing explicit. A key shared by all is merely one key | Gap, following from the one above |
| Stop when the context is unknown | Nothing: there is no context to be unknown | Gap, the same |
| Independent verification | The 11-scenario suite, run apart from both arms; execution evidence bound to digests | Present |
| Know what to re-check after a change | R-STALE, the derived-output links; S6 | Measured, for one context |
| Who decides what correct means | The key's `owner` and `route`; capture and review | Exceeds: the article names nobody |

The article assumes one developer directing agents under one design. The setting knowgov is built for has several squads and an owner per rule. That is where the article is silent and where the register map already answers: architecture stewardship for the capability, the product owner for the cutoff.

## 4. Opportunity canvas and SWOT

| | |
|---|---|
| **Problem** | Two cutoffs can both be approved, for different contracts. Today that reads as a conflict and blocks; modelled as two unrelated keys it passes, and nothing asks which one the task is under |
| **Who has it** | A product owner with more than one contract; a squad asked to re-test after a rule change; a risk function asking which usage was evaluated against which rule |
| **What exists** | S4 and S6 as baselines; the register's impact walk; the usage-to-capability export; AR²'s usage evaluation |
| **Smallest test** | A second synthetic contract on CargoQuote (C2) |
| **What it must show** | No accepted wrong-contract decision; a stop on an unknown contract; a change to one contract invalidating that contract's evidence and no other's |
| **Cost** | Authoring and review per rule rise. Unmeasured, and the pilot must count it |
| **Not claimed** | Any productivity figure |

| | |
|---|---|
| **Strengths** | A pre-registered record with its failures stated. The withholding effect is behavioural (S2, S4, S7). The pieces have separate owners already |
| **Weaknesses** | One model, one synthetic kit, five runs a cell. S3 shows a label does not fix a boundary. The capability-to-rule link is a demo's reading |
| **Opportunities** | The article's central example is unmeasured by its author and by anyone here. A rule change with the agent version fixed is a re-evaluation trigger AR² does not yet name |
| **Threats** | Telling disjoint applicability from contradiction in general is the completeness and overlap check pumllint's ROADMAP lists under never build, on the solver ground. More specification per rule may cost more than the rework it saves. Borrowing the article's headline would put an unsupported claim beside a supported one |

## 5. Candidates

None is decided. Each would need its own decision or task.

- **C1, a reading spike, no harness change.** Express contract B on a patched kit two ways, as a second value under `S-accept|max` and as a second key, and record what `r_conflict` and `gate` return for each. It settles whether the existing subject configuration can carry applicability by naming alone, and what that cannot say (an unknown contract).
- **C2, a pre-registered wave.** Contract A as today (accept through 41, review from 42); contract B accepting through 39, review from 40; the outage rule common to both. Cells: both approved, the contract unidentified, B changed alone, the shared rule changed. Expected outcomes frozen first, with the run count, which five a cell does not settle. The record and the kit stay in pumllint and are vendored here, as now.
- **C3, nothing to build on the register side.** The export, decision 0023 and the impact walk suffice to list candidate usages. The link from a usage to the rule revision it was evaluated against belongs in AR²'s evaluation evidence, not here and not in the register.
- **C4, park.** A general overlap or completeness rule over applicability. In C2 an overlap is one planted, enumerated cell.
- **C5, a positioning line.** What may be said: on one model and one synthetic kit, withholding generation on a missing or contradicted rule prevented five unsupported builds in each case, and labelling an ambiguity did not. Nothing about speed.
- **C6, agentbench-lab second, not first.** The harness here already has both arms, `abstain` and the suite. The benchmark would need a workload and a score for a correct refusal.

## 6. What would reopen this

- The article's author, or anyone, publishing a measured comparison of the method.
- C1 showing that naming carries applicability, which shrinks C2 to the unknown-contract cell.
- AR² adopting its proposed capability-citation row, or naming a rule revision in its evaluation evidence.
- A second model or a second subject repeating S2 to S4.
