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
