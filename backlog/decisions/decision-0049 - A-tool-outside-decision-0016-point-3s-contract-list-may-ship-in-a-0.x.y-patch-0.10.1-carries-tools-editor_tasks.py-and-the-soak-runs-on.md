---
id: decision-0049
title: >-
  A tool outside decision-0016 point 3's contract list may ship in a 0.x.y
  patch; 0.10.1 carries tools/editor_tasks.py and the soak runs on
date: '2026-11-29T20:40:00Z'
status: accepted
---
## Context

<!-- SECTION:CONTEXT:BEGIN -->
decision-0016 point 2 says a 0.x.y patch carries "a fix, a documentation change or a dependency pin", and that any contract change, additive or breaking, is a minor that restarts the freeze. Amendment A1's soak restarted with 0.10.0 on 2026-11-28, so 1.0.0 comes no earlier than 2026-12-28. Since 0.10.0, `main` has gained `tools/editor_tasks.py` (task-0377, #613) and its evidence placement and answer links (task-0379, #616). The tool writes a task file and a project file for the maintainer's private VS Code guidance extension from an instance's files. None of it is on point 3's list of contracts at 1.0: the gate command, the schemas under `harness/schemas/`, the instance layout, the store port, the subject manifest, the MCP tools and prompts, the documented `KG_*` settings, the page's HTTP API, `instance/ci/`, the image's name and tags, and the format versions. It is a feature, though, and point 2 names no feature. The lighthouse candidate's instance pins a knowgov commit from before 0.10.0 and needs a release that carries the tool.

Put to the maintainer on 2026-11-29 with three options: (a) a 0.10.1 patch, (b) 0.11.0, (c) no release and a pin to an untagged commit. The maintainer, 2026-11-29: "(a) as advised". On recording it as this decision, the same day: "as advised".

## Opportunity canvas

- **Problem:** a feature outside the contracts has no release to ship in without restarting the soak.
- **Who is served:** the lighthouse instance, which runs the tool from a named release; the maintainer, whose 1.0.0 date holds.
- **Solution:** a patch may carry a tool, option or file outside point 3's list, and says so in its CHANGELOG section. A change to anything on that list stays a minor.
- **What it costs:** one reading of point 2, recorded here, and a release PR whose intro names it.
- **How we know it worked:** the instance moves to the tag, and no contract element changes between 0.10.0 and 0.10.1.

## Fit/gap

| Must satisfy | Fit | Gap |
|---|---|---|
| decision-0016 point 2: contract changes restart the freeze | Fit: the tool is not a point 3 contract, so nothing restarts | |
| decision-0016 point 2: a patch is "a fix, a documentation change or a dependency pin" | | Gap: a feature is none of the three; this decision is the reading that closes it |
| decision-0016 point 4: the lighthouse runs on the contracts unchanged | Fit: it can pin a tag that carries 0.10's contracts unchanged | |
| decision-0003: VERSION and CHANGELOG move together | Fit: the release PR moves both | |

## SWOT

| | Helpful | Harmful |
|---|---|---|
| **Internal** | **S:** the soak and its date hold; the lighthouse pins a tag; the dependency pins ride the same patch | **W:** "patch" stretches past point 2's three words; a reader of SemVer expects a feature in a minor |
| **External** | **O:** the lighthouse starts its run on 0.10's contracts from a named release, the evidence point 4 asks for | **T:** the reading widens until a contract-adjacent change rides a patch; point 3's list is the line, so a change on it is never a patch |
<!-- SECTION:CONTEXT:END -->

## Decision

<!-- SECTION:DECISION:BEGIN -->
1. Besides fixes, documentation and dependency pins, a 0.x.y patch may carry a tool, an option of a tool, or a file that is not on decision-0016 point 3's list of contracts. Its CHANGELOG section says that it changes no contract.
2. A change to anything on point 3's list, additive or breaking, stays a minor and restarts the freeze. Point 2 is unchanged.
3. 0.10.1 carries `tools/editor_tasks.py` (task-0377, task-0379), the compose pin to v0.10.0 and the tool pins of #587 and #615. The soak runs on: 1.0.0 no earlier than 2026-12-28.

## Advice

(a), as the drafter advised and the maintainer chose. The soak measures contracts, and this tool is not one, so (b) would restart it for nothing. (c) would leave the lighthouse on a commit no release names, which is weaker evidence for point 4.
<!-- SECTION:DECISION:END -->

## Consequences

<!-- SECTION:CONSEQUENCES:BEGIN -->
- The 0.10.1 release PR (#617) moves VERSION and CHANGELOG and cites this decision; its intro says that no contract changed.
- The lighthouse instance moves its knowgov pin to the v0.10.1 commit once the Release is published.
- From 1.0.0, point 7 governs (SemVer proper): a feature raises the minor, and this reading lapses.
<!-- SECTION:CONSEQUENCES:END -->

## Alternatives

<!-- SECTION:ALTERNATIVES:BEGIN -->
- (b) 0.11.0: formally clean, but restarts the soak (1.0.0 no earlier than about 2026-12-29).
- (c) No release: the instance pins `main`'s merge commit, untagged.
<!-- SECTION:ALTERNATIVES:END -->
