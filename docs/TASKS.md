# Task register

## Local committee edition

Lucas prioritised the recovered public experience, new logo and committee updates.
The prototype on codex/committee-site uses Django locally. See [guide](COMMITTEE-SITE.md).
Next, independently check roles, draft privacy, notices, PDF replacement,
search, newsletter history and mobile layout. Use only temporary data.
R3 and A3 still apply to hosting and any future booking or payment work.

## Requirements and architecture

| ID | Owner and state | Dependency | Deliverable and acceptance |
|---|---|---|---|
| R1 | ChatGPT draft ready | Tagged reference and initial feedback | [Requirements](REQUIREMENTS.md) separates evidence, proposals and unanswered decisions |
| A1 | ChatGPT draft ready | R1 | [Architecture](ARCHITECTURE.md) compares three approaches and defines system boundaries and failure cases |
| A2 | Claude complete | 502fad3 | Independent written review of gaps, alternatives and scenario coverage. Cite IDs, evidence and assumptions. No repository edits |
| R2 | ChatGPT complete, [blank sheet](COMMITTEE.pdf) | A2 | Consolidate findings into a short club decision sheet. Assign an owner and consequence to each unresolved launch question |
| R3 | Lucas and club pending | R2 | Confirm launch scope, current content, operational rules, data handling, budget and who can approve each |
| A3 | ChatGPT pending | R3 and authorised provider evidence | Compare feasible options against agreed scenarios, cost and exit plan. Claude checks evidence before Lucas selects an approach |

### A3 comparison sequence after R3

1. Lucas obtains written provider acceptance for the actual club activities, including
   any relevant sales, before selection or spending. Document scope and exclusions privately.
2. ChatGPT prepares equivalent trials for two content platforms and, only if
   a pilot is approved, two booking products. Use the scenarios in ARCHITECTURE.md.
3. Compare verified AUD quotes, tax basis, annual renewals, transaction costs,
   support, volunteer hours and exit costs. Claude reviews evidence and missing
   results. No purchase, account creation or real bookings without fresh authority.

The lead maintains shared files. No live integration, purchase or implementation is part of these tasks.

## Preservation history

B is defined in TEAM.md. ChatGPT maintains this register and coordinates integration.
Claude returns findings separately to avoid simultaneous edits.

| ID / priority | Owner and state | Dependency | Output and acceptance |
|---|---|---|---|
| P0-01 | ChatGPT complete | B | Baseline reproduced, totals and byte comparison in TEAM.md |
| P0-02 | ChatGPT implemented | P0-01 | scripts/compare.py and compare.html, toggle and map heights checked at both widths, no site changes |
| P0-03 | Claude complete, pass with findings | B only | Independent four-page visual report per CLAUDE_HANDOFF.md with reproducible evidence or explicit gaps |
| P0-04 | Claude accepted | 0001b05 | Compare viewer on/off with ordinary preview, verify unchanged geometry and links, flag obscured or mislabelled media |
| P1-01 | ChatGPT complete | B | Check all ten PDF routes, MIME types, signatures, manifest hashes and internal links. Report per-file exceptions without editing originals |
| P1-02 | Claude complete, F5 closed | 0001b05 | Check search, legacy notice, mobile menu, carousel, audio and share destinations without sending data. Report each outcome and distinguish third-party failures |
| P1-03 | ChatGPT F1, F2, F5 and F6 closed | Confirmed defect from reports | One focused fix per commit with regression coverage. Edit scripts/prepare.py or recovery-client.js first, rebuild site/ and review only expected output. Leave archive intact |
| P1-04 | Claude accepted F1, F2, F5 and F6 | Exact candidate and diff | Reproduce original issue and confirm fix on both widths, rerun tests/build/check in disposable checkout and explain any changed totals. Lead records acceptance or reopens |
| P2-01 | ChatGPT blocked on evidence | Authorised additional source | Reconcile dated pages or missing documents with provenance and hashes. Claude checks every proposed substitution before acceptance |
| P2-02 | ChatGPT complete, see [handover](HANDOVER.md) | QA reports and resolved findings | Final handover identifies candidate SHA, changed paths, results, unresolved limits and approval needed. No merge or release |

One writer per path. ChatGPT owns scripts, generated site, tests and shared docs.
Claude owns independent evidence and may propose patches separately only after assignment.
If ownership changes, freeze overlapping paths and have the other assistant review.
Run python -B -m unittest discover -s tests -v, python -B scripts/prepare.py and
python -B scripts/verify.py with Node available. Use a disposable copy for builds.

## 27 December 2026 handover

Claude reviewed B at 1280 x 900 and 390 x 844 on Home, Contact, Newsletter and
History. No missing photographs reported. See VALIDATION.md for integration results.
Claude accepted P0-04 and P1-02 and verified F1 at 0001b05. Claude independently
accepted F5 at b252cb5d23d82ce2524b9215ae2e5ff27aea9143. See VALIDATION.md.
F2 closed by Claude at 7bb71b9. F3 complete, keep both SDKs. F4 unchanged.
Claude accepted F6 and passed the preservation assessment at c65c483.
Defer the 768px column limit to a separate redesign brief. P2-01 remains
conditional on an authorised source. Compare privately before proposing edits.
