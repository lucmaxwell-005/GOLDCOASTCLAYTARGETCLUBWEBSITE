# Preservation review — 9 December 2026

Reviewed Claude's published follow-up at
`c46b31529e9e2beaa9d850617bb0de8b128e451a` against main
`4f168011eaaba9de6d331c00749862fc58124acf`. New work is on
`codex/preservation-verification`, based on Claude's head. Neither branch has
been merged. No deployment, DNS change, redesign or new feature was performed.

## Standards

Two material findings in independent read-only review, both corrected:

- A URL with encoded Windows traversal segments could escape the document
  destination. Recovery now rejects ambiguous paths before a network request
  and checks resolved containment before writing. Encoded ordinary filenames
  remain supported.
- HTTP redirects were discarded, making document provenance inaccurate.
  Actual HTTP response URLs and replay timestamps are now retained separately
  from logical deployment routes. Keeping the original route avoids breaking
  `recover.py`'s existing cache reuse.

Follow-up review found no remaining material implementation defect. It also
caught a misplaced provenance assertion in the new tests; that assertion was
corrected and all eight tests then passed.

## Spec

Two material findings in independent read-only review, both corrected. One is
the redirect-record finding above. The other is an inherited Mail share link
whose body contained only a relative path. The compatibility client now makes
that body absolute using the serving origin while preserving the existing
subject encoding and other fields. Generated `site/assets/recovery.js` matches
`scripts/recovery-client.js`. Follow-up review found no remaining material
spec finding in these changes.

These counts represent three distinct defects; the redirect issue appears on
both review axes. Independent review supplements the checks below.

## Checks and requirement coverage

Commands from the repository root:

```text
python -m unittest discover -s tests -v
npm run build
npm run check
```

The focused tests use temporary directories and mocked responses. They perform
no public requests and alter no recovery inputs.

| Requirement | Exact test name |
| --- | --- |
| Reject encoded Windows traversal | `test_encoded_windows_traversal_is_rejected` |
| Contain the resolved output path | `test_resolved_destination_cannot_escape_site` |
| Retain ordinary encoded filenames | `test_encoded_filename_stays_inside_site` |
| Reject unsafe URLs before requests | `test_unsafe_url_is_skipped_before_request` |
| Preserve the final HTTP response URL | `test_get_retains_final_response_url` |
| Distinguish origin redirects and preserve route | `test_origin_redirect_has_explicit_provenance` |
| Keep archive-backed documents at the original deployment path | `test_archived_document_keeps_original_deployment_route` |
| Record redirected capture date separately from requested date | `test_archive_redirect_records_actual_capture` |

Baseline verification reproduced 4,552 checks, zero errors and ten documented
warnings; a baseline rebuild produced no changes. The corrected build retains
those totals: 54 generated HTML files and ten PDFs. The warnings are the nine
unavailable sitemap resources and the original `?page_id=308` link.

## Public-source and browser checks

One cautious origin GET to `/newsletter/` still returned HTTP 503 on 9 December
2026. WordPress page requests stopped. No content was recovered in this pass
and no existing inventory, original response bytes or provenance was changed.
Claude's five PDF recoveries and `marker3.png`, downloaded from the origin on
9 December 2026, remain preserved with their existing evidence and hashes.

In the in-app browser against `http://127.0.0.1:4173`:

- Navigated to all 54 generated HTML routes, waited for DOM content readiness,
  read their accessibility states and inspected the captured error log. All
  loaded; this was a page-load smoke check, without waiting for every delayed
  widget or testing every interaction.
- The error log recorded a Facebook-hosted script's non-fatal HTTP 404 for
  `/platform/plugin/page/logging/`. The live Facebook widget also displayed the
  club page. This external-service error remains; it is not a local syntax
  error and was not removed by changing the preserved integration.
- The audio player initialised with a Play control and 03:34 duration. Its
  Mail link body was the absolute preview page URL, and its subject retained
  `Entry%20with%20Audio`. No share or email action was invoked.
- Inspected the carousel at 1280 × 900 and 390 × 844. Both original slides
  rendered, autoplay advanced, and the numbered selectors changed slides.
  The mobile viewport override was reset afterwards.
- The comment form and its original action remain present. The client handler
  intercepts submission and explains the unavailable WordPress service. That
  handler was inspected in source; its notice was not triggered, because no
  comment submission was made. This interaction is not claimed as browser-tested.

## Remaining limits

The 27 dated archive fallback pages remain June–August 2026 material. A newer
newsletter cannot be confirmed; the latest publicly evidenced issue remains
December 2025–January 2026. The missing legacy page and nine sitemap resources
remain unavailable. Earlier-generation URLs remain evidence only.

No subscriber database, mailboxes, WordPress publishing service or other private
backend was recovered. Search needs JavaScript and does not index PDF contents;
comments remain read-only and an embedded map needs club-controlled setup.
Third-party account control and live service reliability are unverified.
`archive/summary.json` remains the original crawl summary. This review does not
establish pixel-perfect parity with the inaccessible origin or readiness for
production cutover.
