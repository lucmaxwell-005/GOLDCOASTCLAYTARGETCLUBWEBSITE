# Preservation scope

The club expressly authorised copying its existing public website because the
current host is shutting down. This pass preserves the published site, rather
than redesigning it or implementing new bookings. Production deployment, DNS and
domain changes remain separate work requiring the user's prompt.

## Source and recovered copy

- Source: https://www.goldcoastclaytargetclub.com/
- `archive/original/`: original HTML, XML, CSS and JavaScript response bytes.
- `archive/inventory.json`: source URL, final URL, HTTP status, stored path,
  byte length and SHA-256 for each recorded response.
- `site/`: portable HTML and downloaded images, documents, fonts and scripts.
  Binary originals are stored once here and checked against the manifest.
- `archive/failures.json`: source URLs which could not be captured.
- `archive/forms.json` and `archive/external-links.json`: integration inventory.
- `archive/archive-recovery.json` and `archive/document-recovery.json`: logs of
  each Internet Archive page recovery and each targeted document recovery run.
- `archive/historical-site-urls.json`: evidence-only list of archived URLs from
  the club's earlier website generations; none of it is imported.

One public archive response (Contact) has the old host's embedded Google Maps
browser key removed. Its raw bytes are retained locally in Git metadata, outside
tracked source; `source_response_sha256` records the raw hash and `redactions`
explains the omission. The ordinary archive hash checks the redacted copy.
The existing link opening Google Maps is retained. With Lucas's approval, the
always-visible fallback now reads "Open location in Google Maps ↗" in place of
the theme's visitor-disabled message. The original words remain in the archive.
The destination, new-tab behaviour and centred half-width layout are unchanged. An embedded map on a new
domain needs club-controlled Maps configuration in a later deployment phase.

The crawler follows public sitemaps and page/document/asset references. It does
not authenticate or enumerate private content. The source REST API explicitly
denies anonymous access; that restriction is respected. Unlinked uploads,
WordPress PHP/theme source, settings, users, drafts and private records require
an authorised export from the old installation.

Some WordPress pages became unavailable under the old site's Shield rate limit.
For these, `scripts/recover_archived.py` obtains the latest available dated
Internet Archive response. Those records have `provenance: internet_archive`,
`archive_timestamp` and `retrieved_from` fields. They are dated fallbacks, not a
claim that the page still has exactly that content today. The newsletter fallback
is from 10 July 2026 and links the December 2025–January 2026 newsletter PDF.
Unlinked or later uploads cannot be guaranteed without the original account.

## Newsletters and other documents (follow-up, 9 December 2026)

The /newsletter/ page has only ever linked one issue at a time. Its archived
captures (21 Feb 2024 to 10 Jul 2026) link, in turn, January 2024, July 2024,
March 2025 and December 2025–January 2026. No capture after 10 July 2026 exists
and the origin still refuses page requests, so a later issue cannot be confirmed.
December 2025–January 2026 remains the latest issue with public evidence.

The three superseded newsletters and the 2024 new-member and renewal forms
(listed in the archive's index of public uploads) were downloaded from the
origin itself on 9 December 2026: static uploads were still served while
WordPress pages returned HTTP 503. They sit at their original upload paths, so
old links resolve, but the recovered pages are not edited to link them. Each
inventory record has `provenance: origin`, `retrieved_at_utc`, the reason it is
in scope (`evidence`) and its SHA-256. `scripts/recover_documents.py` performs
these targeted recoveries: one origin request per file, then the latest HTTP 200
archive capture, with PDF-signature checks and no retry loop. Contact's map
marker image (`marker3.png`, referenced by its original map configuration) was
recovered the same way. `recover_archived.py` now appends to its log rather
than replacing earlier provenance entries.

Targeted document recovery rejects decoded backslashes and dot path segments
before requesting a URL, and checks that the resolved destination stays inside
`site/` before writing. New records retain `final_url` as the source route for
compatibility with the crawler's cache. `response_url` and `retrieved_from`
record the actual HTTP response URL after redirects; an origin redirect is
labelled `origin_redirect`. Archive recovery separately records the requested
capture timestamp and the timestamp observed in the final replay URL. An
unrecognised redirected replay has a null actual timestamp. Existing capture
records are unchanged; these fields apply to future targeted recoveries.

The sitemap index lists eight sub-sitemaps and an XSL stylesheet. None was
captured before the rate limit and none is in the Internet Archive. They are
recorded in the inventory as unavailable rather than regenerated; verification
reports them as documented warnings.

## Compatibility work

Original wording, layout classes and published assets are retained. Internal
references are rewritten to local paths so they do not depend on the old domain.
The static copy omits expired Shield anti-bot scripts/traps and WordPress-only
discovery metadata. Original response bytes remain available for comparison.

The existing search forms use a local index of recovered public page text.
Enfold's PHP-based incremental search is disabled; submitted searches use the
same site's header, typography and footer. Search does not index PDF contents.
Legacy `page_id` links that were missing at source receive an explanatory notice.
The legacy `?page_id=308` shooting-programme link returned HTTP 404 on the source
before the rate limit and has no available public archive. The normal shooting
programme navigation remains available. Published blog comments are retained;
new comment submissions explicitly report the missing WordPress service.

URL rewriting changes only references it can map. Other URLs are left exactly
as published: JavaScript-escaped URLs are not escaped again, CSS `url()` keeps
its original quoting, and `url()` rewriting is not applied to JavaScript files
(it previously corrupted `createObjectURL(...)` in the media player and broke
the Facebook SDK copy on Contact). The WordPress emoji settings were already
omitted, so their inline loader is now omitted too; it threw on every page.
Share buttons on the theme's sample posts embed the old domain; the recovery
script points them at the domain serving the copy, at view time.

Newsletter PDFs, programme PDFs and membership forms are preserved as downloads.
Public pages do not provide the WordPress publishing interface, subscriber
records or mailboxes. Any such private capability needs account/export access;
it must not be represented as recovered merely because its page was copied.

Contact retains both Facebook loaders. A generated block display rule keeps
the widget at its column width during repeated SDK measurements. It does not
scale the iframe or change the theme columns. See VALIDATION.md for limits.

VoucherCart, Facebook and other third-party destinations stay with their
existing services. Their account control and live availability are separate
from preserving their links. No submissions or payments are made during QA.

## Recovery and preview

Use `npm run recover` only while the old host is still available. It reuses
recorded original files and requests missing content sequentially, with a
five-second gap. HTTP 503 stops WordPress page crawling so rate limits can
expire. `--assets-only` requests static files with at most two concurrent
downloads and records unavailable assets without repeatedly retrying them.
Avoid concurrent crawlers. Afterwards run `npm run build` and `npm run check`.

`npm run preview` serves only `site/` on http://127.0.0.1:4173. Do not serve the
repository root: original response archives are reference material.

`wrangler.jsonc` prepares an ordinary Cloudflare Workers static-asset deployment.
Only `site/` is published by that configuration. No credentials are in source.
No live Cloudflare project, domain, DNS change or deployment is created in this
preservation pass.

## Updating published content later

Keep a new PDF under its intended `site/wp-content/uploads/YYYY/MM/` path and
update its link in the corresponding HTML page. Preserve an unchanged recovery
baseline first. The user will decide the future editing/publishing workflow
after accepting the recovered copy.
