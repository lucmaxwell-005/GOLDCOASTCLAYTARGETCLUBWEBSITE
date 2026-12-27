# F6 Contact widget compatibility

Claude accepted F2 at 7bb71b96346e86d8510f1cc0bcbc190bed9106a8. The prior
F3 comparison kept two loaders in both cases. It did not isolate a second
parse. In Chrome, unchanged Home, Newsletter and History each requested one
card with container_width 242 at 1280 x 900 and 332 at 390 x 844. Contact
requested that same width then zero, producing a clipped 500px iframe.

The Contact-only display:block rule keeps the original column measurable.
Three in-memory trials and two rebuilt loads per target viewport returned
one request and one iframe per load. Wrapper clientWidth, scrollWidth and
iframe width matched at 242 and 332 respectively. The club name and Follow
button were visible. Only read-only Facebook and CDN traffic was allowed
outside localhost. No social controls were activated.

At 768px, two rebuilt Contact loads requested 137px but received 180px.
The 43px excess remains clipped. A different footer layout requires a
separate brief. Historical rendering and resize without reload remain unknown.
Rebuild changed only site/contact/index.html. Eight tests passed and 4,553
checks returned zero errors and ten known warnings. Claude independently accepted F6 at
c65c4834c9be03ecacdd4ee84fc70a2a649d6d86. With Facebook blocked, Contact
matched the prior commit at 1280, 768, 390 and 320px with scripts on and off.
Claude confirmed the corrected request separately. Only ChatGPT observed the
finished live card inside the rebuilt page. See [final assessment](HANDOVER.md).

# F2 and F3 follow-up

From 848f732847f16957e03c0f422f618343c15fc215, changed only the generated
Contact map label through prepare.py. Chrome at 1280 x 900 and 390 x 844
confirmed 640 x 250 and 195 x 250 boxes. The label fit on one and two lines
respectively. The destination, target and rel were retained. No link was opened.

F3 used fresh Chrome contexts on local Contact with external traffic restricted
to read-only Facebook and CDN requests. The plugin document returned HTTP 200
and the club name was present at both widths. The local SDK warned about its
age. Substituting the original live en_US loader in memory removed the warning
but did not resolve F6. No loader change was made. No social actions were taken.

F6: the 500px iframe was clipped by overflow-hidden footer wrappers measuring
241.89px desktop and 331.5px mobile. The page itself did not overflow. This
also occurred with the live loader. The comparison did not establish historical
rendering or test other browsers. Do not treat a successful response as proof
of full visibility. A responsive change needs review against preservation scope.

# Independent review and legacy notice follow-up - 27 December 2026

Claude reviewed 0001b05b326d36c299485f3ad03c5c05b45d1dc7 and reported pass
with findings. F1 closed at five widths from 320 to 1920px. P0-04 accepted
on Home, Contact, Newsletter and History at desktop and mobile widths.
P1-02 passed navigation, carousel, search, audio, share and map link checks
with one cosmetic finding (F5). External traffic was blocked. No unintended
content changes reported. Linux rebuilds differed only in line endings on
75 files. Do not normalize archived sources.

N1: the inline map check cannot detect every CSS override. Measure rendered
geometry when changing the theme or map. N2-N4: see TEAM.md for viewer limits.

Claude independently accepted F5 on 27 December 2026 at
b252cb5d23d82ce2524b9215ae2e5ff27aea9143. The recovery client wraps its
status paragraph in the theme container. Claude found no unintended changes
from 0001b05 and confirmed the source and generated scripts were identical.
The independent verification reproduced the local results with Node present,
4,553 checks, zero errors, ten known warnings and eight passing unit tests.
Local Chrome with external requests blocked reproduced the old homepage x=0.
Both reviews covered /, /contact/ and /history/ with ?page_id=308 and ?p=308.
In all 18 cases the status paragraph aligned with the first footer column (x=50 at
1280 and 768, x=29.25 at 390), without horizontal overflow. All nine plain
route checks had no notice. Claude traced a transient one-pixel height change
to carousel initialization on both commits. Coverage was limited to Chromium
with external requests blocked. The missing legacy page itself remains unavailable.

# Contact correction and PDF audit — 27 December 2026

Claude reported P0-03 pass with findings against
6e597cce753edcb20fab8fa33e8f16710ddeeadf. The archived Contact stylesheet sets
50% width and 25% left margin on the map class removed by the fallback.
The generator now applies those dimensions directly, preserving the 250px
height, link text and destination without invoking the theme map script.

The new verifier check failed on the old output and passed after rebuilding.
4,553 checks, zero errors, ten unchanged warnings and eight passing unit tests.
Chrome with external traffic blocked measured x=320, 640 x 250 at 1280 x 900
and x=97.5, 195 x 250 at 390 x 844. Toggling viewer guides kept the box fixed.
Link text wrapped within the mobile box. No horizontal page overflow.
Independent review passed as recorded above.

All ten local PDF routes returned HTTP 200, application/pdf and PDF signatures.
Response SHA-256 values matched inventory.json. All five distinct direct PDF
links in generated HTML resolved. The other five historical files remain at
their preserved paths. This checks delivery and integrity, not document content.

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
