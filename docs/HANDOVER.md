# Public website preservation handover | P2-02

Claude passed the independent preservation assessment on 27 December 2026.
The reviewed commit is `c65c4834c9be03ecacdd4ee84fc70a2a649d6d86` on
`codex/primary-preservation`. No material recovery defect is known. This
assessment covers a static public copy. Production approval is separate.

## Evidence and scope

- Against takeover baseline `6e597cce753edcb20fab8fa33e8f16710ddeeadf`, the
  changed site files are `site/contact/index.html` and `site/assets/recovery.js`.
  Tooling changes are in `scripts/prepare.py`, `scripts/recovery-client.js`,
  `scripts/verify.py`, `scripts/compare.py` and `scripts/compare.html`.
  Other changes were documentation. No archived sources or PDFs changed.
- F1 and F2 restored the map dimensions and clarified the link. F5 aligned the
  legacy notice. F6 stabilised Facebook sizing on Contact. Both SDKs remain.
  The offline widget may collapse and the 768px footer still clips the card.
- Claude compared text, links and images on 52 source-backed pages. Search and
  404 are generated. Detailed visual checks covered Home, Contact, Newsletter
  and History in Chromium. ChatGPT verified all ten PDF downloads and hashes.
- Final Windows rebuild reproduced all 278 site and 120 archive files byte for
  byte. Claude saw only line-ending differences on Linux. Eight tests passed.
  The verifier ran 4,553 checks with zero errors and ten known warnings
  covering eight sub-sitemaps, one stylesheet and the legacy page_id=308 link.
  See [validation](VALIDATION.md) and [restoration](RESTORATION.md).

## Priorities for Lucas and the club

1. Confirm whether the former host still retains backups and when they expire.
   Request a private transfer of the WordPress database, uploads, themes,
   plugins and configuration to club-controlled storage. Confirm registrar,
   DNS and hosting account control. Keep exports, credentials and member
   records outside Git and assistant conversations.
2. If authorised material becomes available, compare it privately against the
   reviewed commit. Prioritise the 27 dated fallback pages, unlinked uploads
   and any newsletter after December 2025–January 2026. Report differences
   before altering the copy. No private backend was recovered.
3. Lucas approved the tag `preservation-reference-2026-12` at the reviewed commit. Keep future work on a
   separate branch. Merging, launch, DNS changes and redesign require separate
   approval.

## Separate launch and redesign work

Before launch, confirm current club content and service ownership. Resolve
relative canonical URLs and the robots sitemap address, missing sitemap
resources and unavailable RSS feeds. Decide how to handle comments, the map
and Facebook loaders. Test accessibility, Safari, Firefox and real devices.
Only serve `site/`. Keep the archive private.

Leave demonstration posts, dated wording, tablet footer layout and carousel
captions for a new brief. Bookings, payments and staff editing remain unscoped.
