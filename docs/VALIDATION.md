# Codex verification — 9 December 2026

See [PRESERVATION_REVIEW.md](PRESERVATION_REVIEW.md) for the independent review
of Claude's commits, three preservation fixes, eight regression tests, the
54-page browser smoke check, the external Facebook error and remaining limits.
The corrected build passes 4,552 checks with zero errors and ten documented
warnings. No new content was recovered, merged or deployed during this pass.

# Follow-up validation — 9 December 2026 (claude/preservation-follow-up)

Started from main at 4f168011eaaba9de6d331c00749862fc58124acf. The existing build
and verifier reproduced the recorded baseline (3,007 checks, 0 errors, 1 warning).

`scripts/verify.py` now also checks script-embedded local assets, PDF signatures,
sitemap/robots targets (documented gaps are warnings, anything else an error),
doubled URL escaping, unchanged JavaScript calls, and JavaScript syntax (when
Node is installed; otherwise a warning). Run against the 4f16801 build, the new
checks fail on the Facebook SDK syntax error, the altered media-player and emoji
scripts, sixteen files with doubled escaping and the missing map marker. The
follow-up build passes: 4,552 checks, 0 errors, 10 warnings (nine documented
sitemap gaps and the original `?page_id=308` link).

Browser checks in the in-app browser at http://127.0.0.1:4173 after rebuilding:

- No new console errors on the homepage, Contact, an audio post, a monthly
  archive and History. The emoji-loader error (every page) and Contact's
  Facebook SDK syntax error are gone; the audio post's media player initialises.
- `?page_id=308` shows the legacy-link notice. Search returns local results.
- At 375 × 812 the burger menu opens with the original navigation; its
  Newsletter item opens /newsletter/, which links the December 2025–January 2026
  PDF. Contact's open-in-Google-Maps fallback link is present.
- All ten local PDFs return HTTP 200, application/pdf and a PDF signature.
- Share buttons on sample posts point at the serving domain, not the old one.
- No booking, payment, email, share or comment submission was sent.

These remain representative checks, not proof of every interaction or of
pixel-level parity with the rate-limited origin.

# Observed validation — 9 December 2026

The root agent checked the generated site through the in-app browser at
http://127.0.0.1:4173. These are observed checks, not an exhaustive audit of
every historical page or an assertion of pixel-perfect parity against the
now rate-limited origin.

- Desktop homepage at a 1280 × 900 viewport: original header, navigation,
  carousel images, captions and content layout render. The carousel advances.
- Mobile homepage at 390 × 844: content fits the viewport; the original burger
  menu opens and exposes the original navigation and voucher destination.
- The mobile Newsletter item opens /newsletter/. Its PDF button references
  the local December 2025–January 2026 newsletter file.
- Submitting “coaching” through the existing search control opens local results
  containing Coaching and relevant recovered pages.
- Contact retains the address, existing email destination and VoucherCart link.
  Its original open-in-Google-Maps link remains usable; the old API-key-bound
  embed is replaced by that existing fallback.
- Homepage image and stylesheet URLs observed in the DOM all resolve under
  localhost, including the downloaded Open Sans stylesheet. Facebook and
  VoucherCart remain their original external services.
- No booking, payment, email or comment submission was sent during validation.

Run `python scripts/verify.py` for the current checksum, required-route and
local-reference results. That check does not prove private WordPress functions,
third-party account ownership, PDF-content search, all browser interactions or
production availability.
