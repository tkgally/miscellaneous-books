# Boxiana, the single-volume edition

Request: r005, part 3. Decisions and what preflight will want: `notes/boxiana.md` §The single-volume edition.

## Status
Published 2026-12-30 (v1). Next: only if New Series II is found (a book of its own, then a new version of this one: add the part at
offset 6000 in `compile.json`), or if a volume's pages change (then: `python3 tools/compile_volumes.py books/boxiana`, preflight,
a new version). A cut whose words no longer stand once on their leaf stops the compile. `quality_audit.py` leaves
compiled books out of the periodic audit (changed after publication, in a pull request of its own).

## Decisions
- One version of a report, letter, or song that Vol. IV and New Series I both print (Tom: "only one version of any essay that has
  multiple versions"), applied to reports, letters, and accounts: **assumed**, question in `notes/preferences.md`. 55 cuts
  (`compile.json`): 49 in Vol. IV, 6 in the New Series, about 41,000 words. The fuller version is kept; where alike, Egan's.
  Chosen by two subagents (session model: Opus), which read every seam. Where Vol. IV was fuller and kept: the remarks before the
  second Randall–Martin fight and the fight itself (NS pp. 102–114, the least certain choice: each has matter of its own), Davis–Turner,
  Spring–Langan letters. Some of Badcock's short footnotes and remarks go with the reports cut; the separate volumes keep them.
- Waivers: `leaves` one by one (title pages and contents left out; leaves emptied by a cut), `meta` (no Archive identifier),
  `source` (no Drive cache of its own: the images are cached with each volume).

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |
|---|---|---|---|---|---|
| Re-transcription check | 2026-12-30 | reader claude:claude-opus-5-6 | 40 (39 compared) | 4.29 | p4516, partly cut, compared by hand: same words |

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|
| 1 | 2026-12-30 | PASS (tools@dec8ba29) | 0 errors in 11,866 words; 19 differences, all the re-reading's (a long footnote read as verse, III p. 107) | first publication |

## Known issues
