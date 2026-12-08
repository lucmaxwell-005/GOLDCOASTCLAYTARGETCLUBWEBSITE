# Recovery status — 9 December 2026

This is a portable recovery of the club's authorised public website for the
closing-host migration. `site/` packages recovered wording, layouts, navigation,
images, fonts, scripts and downloadable documents. It is not a WordPress
database/PHP backup or a private-account export. Preservation remains the scope;
redesign, new bookings, deployment and DNS/domain changes require another user
prompt. See [README](../README.md) and [restoration notes](RESTORATION.md).

The [inventory](../archive/inventory.json) and [summary](../archive/summary.json)
record 277 response entries: 275 successful responses covering 268 distinct stored
paths, plus two failures. The summary's `html_pages: 59` counts HTML responses,
not unique pages: these map to **52 distinct final source HTML paths**, also
52 distinct stored HTML paths. Eight response
URLs share `a-nice-entry/index.html`, accounting for seven duplicate entries.
There are **54 generated HTML files** in `site/`: those 52 paths plus
`search/index.html` and `404.html`. There are five local PDFs: the newsletter,
three membership forms and a programme document. The summary records
78,013,855 response bytes and `captured_at_utc: 2026-12-08T23:18:17Z`; this is a
summary timestamp, not evidence of simultaneous capture or current content.

Of the captured pages, **27 use Internet Archive fallbacks**: eight dated
10 June 2026, seven dated 10 July 2026 and twelve dated 10 August 2026. Each
fallback record carries `provenance`, `archive_timestamp` and `retrieved_from`;
[the archive recovery script](../scripts/recover_archived.py) explains their
capture. These are historical snapshots, not verified current source pages.
`/newsletter/` uses snapshot `20260710174704` and links the locally preserved
[December 2025–January 2026 newsletter](../site/wp-content/uploads/2025/12/December2025-January2026Newsletter.pdf).
The PDF has an origin-response inventory entry and checksum; its title is not a
claim that it is the club's latest issue. Later or unlinked uploads remain unknown.

Original text responses are retained under `archive/original/`; binary originals
are stored in `site/`, with SHA-256 hashes in the inventory. Contact is the stated
exception: its public archived response has the old Maps browser key redacted,
with `redactions` and `source_response_sha256` metadata. Verification checks the
redacted stored response, not the private raw response. The raw response and
private Git metadata were not accessed for this audit. The
[build script](../scripts/prepare.py) rewrites internal references locally,
removes expired Shield scripts/traps and WordPress discovery metadata, and
replaces Contact's key-bound embedded map with its existing **Open in Google
Maps** link. An embedded map on a future domain needs club-controlled
configuration; it is not restored here. The two
[recorded failures](../archive/failures.json) are Shield login-guard/notbot
JavaScript files returning HTTP 503, not missing content PDFs.

[Client compatibility](../scripts/recovery-client.js) redirects existing search
submissions and `?s=` URLs to local results using 52 recovered page-text entries.
The generated page retains the original header, typography and footer. PHP-based
incremental search is disabled; local search requires JavaScript and excludes PDF
contents. Published comments remain in captured pages; new comment submissions
are intercepted with an unavailable-WordPress-service notice. WordPress
administration, PHP processing, subscriber records, users, drafts, settings and
mailboxes are not recovered. The restoration notes report anonymous REST access
was denied; private capabilities and unlinked files require authorised
account/export access. VoucherCart, Facebook, Google Maps, Vimeo and other
[external destinations](../archive/external-links.json) remain external;
preserved links do not establish service availability or account control.

**Unresolved implementation defect:** the homepage contains two
`/?page_id=308` shooting-programme links. The restoration notes report a source
HTTP 404 and no available archive; this audit did not recheck that externally.
The client attempts to prepend an explanatory legacy-link notice to `main`, but
`site/index.html` has only `div#main`, with no `<main>` element. Consequently the
query displays the homepage without the promised notice. Normal programme
navigation remains available. The verifier warns about this query and skips
checking its destination, so its passing result does not resolve the defect.

Offline checks run against the inspected working tree on 9 December 2026 all
exited zero:

- `C:/Python315/python.exe scripts/verify.py`: **3,007 checks**, 54 HTML files,
  five PDFs, no errors; one distinct warning for `?page_id=308`.
- `node --check scripts/recovery-client.js`: syntax passed.
- `C:/Python315/python.exe -m py_compile scripts/recover.py scripts/recover_archived.py scripts/prepare.py scripts/verify.py scripts/serve.py`: syntax passed.

The [verifier](../scripts/verify.py) checks recorded stored hashes, 15 required
routes and discovered local HTML/CSS references. Syntax checks do not prove
browser behaviour. [Prior browser observations](VALIDATION.md), dated
9 December 2026, report the homepage/carousel at 1280 × 900, the homepage/menu at
390 × 844, Newsletter navigation, a coaching search, Contact and local assets.
They were not repeated in this documentation audit and establish neither
exhaustive interaction coverage nor pixel-perfect origin parity. This audit made
no external requests and performed no submissions, rebuild, deployment or domain
changes.

Next, the coordinator should bind independent review and rerun checks to the
exact reviewed commit, including the defect above. The user then decides whether
to accept this recovery and authorise any further correction, host export or
migration work. Production cutover remains a separate user-controlled step.
