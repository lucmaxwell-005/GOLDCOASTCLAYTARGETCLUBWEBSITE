# Task register

B is defined in TEAM.md. ChatGPT maintains this register and coordinates integration.
Claude returns findings separately to avoid simultaneous edits.

| ID / priority | Owner and state | Dependency | Output and acceptance |
|---|---|---|---|
| P0-01 | ChatGPT complete | B | Baseline reproduced, totals and byte comparison in TEAM.md |
| P0-02 | ChatGPT implemented | P0-01 | scripts/compare.py and compare.html, toggle and map heights checked at both widths, no site changes |
| P0-03 | Claude complete, pass with findings | B only | Independent four-page visual report per CLAUDE_HANDOFF.md with reproducible evidence or explicit gaps |
| P0-04 | Claude pending access | P0-02 exact candidate supplied privately | Compare viewer on/off with ordinary preview, verify unchanged geometry and links, flag obscured or mislabelled media |
| P1-01 | ChatGPT complete | B | Check all ten PDF routes, MIME types, signatures, manifest hashes and internal links. Report per-file exceptions without editing originals |
| P1-02 | Claude ready | B | Check search, legacy notice, mobile menu, carousel, audio and share destinations without sending data. Report each outcome and distinguish third-party failures |
| P1-03 | ChatGPT F1 fixed, awaiting review | Confirmed defect from reports | One focused fix per commit with regression coverage. Edit scripts/prepare.py or recovery-client.js first, rebuild site/ and review only expected output. Leave archive intact |
| P1-04 | Other reviewer per change | Exact candidate and diff | Reproduce original issue and confirm fix on both widths, rerun tests/build/check in disposable checkout and explain any changed totals. Lead records acceptance or reopens |
| P2-01 | ChatGPT blocked on evidence | Authorised additional source | Reconcile dated pages or missing documents with provenance and hashes. Claude checks every proposed substitution before acceptance |
| P2-02 | ChatGPT outstanding | QA reports and resolved findings | Final handover identifies candidate SHA, changed paths, results, unresolved limits and approval needed. No merge or release |

One writer per path. ChatGPT owns scripts, generated site, tests and shared docs.
Claude owns independent evidence and may propose patches separately only after assignment.
If ownership changes, freeze overlapping paths and have the other assistant review.
Run python -B -m unittest discover -s tests -v, python -B scripts/prepare.py and
python -B scripts/verify.py with Node available. Use a disposable copy for builds.

## 27 December 2026 handover

Claude reviewed B at 1280 x 900 and 390 x 844 on Home, Contact, Newsletter and
History. No missing photographs reported. See VALIDATION.md for integration results.
P0-04 and P1-04 can use the same private candidate. Review F1 on Contact with
guides on and off. The original viewer commit 8a1531f predates the correction.
F2 retains the archived words pending approval for a neutral label.
F3 remains open for a live Facebook check. F4 needs no layout change based on
offline evidence alone. Do not invent a widget height.
