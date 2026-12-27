# GCCTC preservation team brief

Approved reference tag `preservation-reference-2026-12` points to c65c4834c9be03ecacdd4ee84fc70a2a649d6d86.
On `codex/requirements-architecture`, read [requirements](REQUIREMENTS.md),
[architecture options](ARCHITECTURE.md) and [current tasks](TASKS.md) first.
The original Claude handoff below is historical. This phase covers planning only.
See the [P2-02 handover](HANDOVER.md) for acceptance evidence and outstanding work.
Use this exact commit for comparisons. Later documentation commits move the branch tip.

Original takeover baseline B = 6e597cce753edcb20fab8fa33e8f16710ddeeadf on codex/preservation-verification.
Repository https://github.com/lucmaxwell-005/GOLDCOASTCLAYTARGETCLUBWEBSITE

Preserve the authorised public copy, including wording, layout, routes, downloads,
external destinations and provenance. Read AGENTS.md, CLAUDE.md, README.md and
the restoration, validation and preservation review documents in docs/ first.
Consult [tasks](TASKS.md), [decisions](DECISIONS.md) and [Claude handoff](CLAUDE_HANDOFF.md).
Use the exact commit in each assignment. Local branches are invisible to other accounts
until explicitly shared. Check for drift before starting. Report differences before integration.

## Verified at takeover

All fetched branches inspected. B still heads the verification branch.
8 tests passed. Isolated build and verification produced 4,552 checks, zero errors,
10 known warnings and identical bytes for 278 site files. The warnings cover eight
sub-sitemaps, one stylesheet and the missing legacy page_id=308. Two failed Shield
scripts in failures.json belong to the excluded anti-bot system.
A local-only Chrome pass at 390 x 844 loaded 54 HTML files with eager image loading.
All 228 img occurrences had intrinsic dimensions. This includes repeats and excludes
CSS backgrounds, live embeds and media absent from the captured markup.

## Comparison preview

Run python scripts/compare.py from the root and open http://127.0.0.1:4174/__compare/
in a browser. Stop with Ctrl+C. The normal preview remains on 4173.
Start on Contact and scroll to the map. Toggle placeholders without moving the page.
Teal guides measure rendered images. Brown identifies the map fallback or an image
that failed to load. The latter can be temporary. Zero-size failures are counted
without inventing dimensions. Use the menu or internal links to compare more pages.
The archived map specifies height 250px. The initial fallback incorrectly filled the page. After F1 the centred box
measures 640 x 250 on desktop and 195 x 250 on mobile. Home carousel guides measured 1280 x 538 and 390 x 164.
These are CSS pixels in the recovered copy. Overlays approximate visible rectangles
during transitions or clipping. They do not establish parity with the live original.
Guides cover img elements and the map fallback. CSS backgrounds and external
widgets are excluded. Use the exact path /__compare/ without query parameters.
The count includes measured guides even when the overlay is hidden.
The viewer does not block external requests. Use local-only network filtering during QA.

## Boundaries and dependencies

27 dated archive pages, unknown newer newsletters, no private WordPress backend,
read-only comments, JS-only search without PDF text, map fallback and external services
remain documented limits. Further recovery needs evidenced public material or an
authorised export handled privately. No secrets, member records, private correspondence,
raw logs with identifiers or account exports in Git, prompts or screenshots.
No live submissions, recovery crawls, new integrations, publishing, merging or DNS work.
The lead records accepted changes and exact QA results in the next handover.
