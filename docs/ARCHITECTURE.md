# Architecture options for club review

Status: proposals D09–D13. No platform or vendor selected. See [requirements](REQUIREMENTS.md).

## Recommendation

Prefer D, a staged version of A, pending committee decisions. Start with club-editable public content and a separate booking service if
online reservations are required. Trial managed products against the same
scenarios before funding custom integration. Keep the tagged recovery available
for comparison. Existing Cloudflare files do not determine the hosting choice.

| Option | Why consider it | Main trade-off | Evidence needed |
|---|---|---|---|
| A. Managed CMS and hosted booking service linked from the site | Editors own pages while booking staff use a dedicated roster. Public content can launch first | Two admin tools, possible duplicated event information and provider limits | Demonstrate staff workflow, accessible mobile checkout, closure updates, export and voucher handling |
| B. Managed WordPress with booking extensions | A single editorial and booking interface may suit staff | Extension maintenance, upgrade compatibility and dependence on plugins | Demonstrate restore, role separation, concurrent reservations and supported till integration. The preserved HTML is not a WordPress installation |
| C. CMS with a custom booking application and relational database | Club-specific allocation or reconciliation can be built if managed products fail | Club must fund maintenance, incident response, backups and support | Identify an essential unmet requirement, confirm provider interfaces and compare ongoing support costs |
| D. Managed content first, hosted reservations later, pay at club | Avoid online payment and voucher integration during a limited pilot | Staff coordinate closures across systems and manage no-shows | Confirm till workflow, staffing and weekly workload. If prepayment is essential, reassess A |

Require written provider acceptance of the club's actual use before selection.
Unknown acceptance blocks selection. Reject an incompatible service regardless
of price. Compare two content platforms first. Compare two booking products
only if the committee wants a pilot. Record a pass, fail or unknown with
dated evidence for every required test. Escalate to custom work only for a
documented essential gap with funded support.

Score each option on required workflows first. Reject any that cannot meet a
mandatory requirement or supply a workable exit path. Then compare editor effort,
accessibility, support, one-time setup, subscriptions, transaction charges,
maintenance and export costs under identical booking volumes. Missing vendor
evidence stays unknown. Include a manual alternative only with club agreement.

## Responsibilities and interfaces

| Record | Authority | Shared information |
|---|---|---|
| Pages, policies, documents and non-bookable events | CMS and approved editors | Public content, revision history and stable paths |
| Sessions and availability | Booking service when enabled | Public session ID, local time, status and booking URL. Link to authoritative availability if no reliable feed exists |
| Reservations and attendance | Booking service and authorised staff | Private booking reference, party size, contact and status. The CMS receives no roster |
| Competition nominations | Club-confirmed external service such as LiveScores | Public link only |
| Pilot payments | Club till and existing payment process | Staff reconcile on site. No money or voucher codes in the booking form |
| Online payments and refunds, later | Payment provider | Hosted checkout and verified references for reconciliation. Keep card details out of club systems |
| Voucher value | VoucherCart, proposed single balance record | Keep existing purchase destination. No second balance ledger or online redemption promise without vendor evidence |

For an informational release, staff own the calendar and reconcile phone and
email enquiries manually. Before switching, reconcile cross-over bookings,
assign stable session IDs and agree when the booking service becomes authoritative.
Never operate two independent availability lists. A public calendar failure
must offer a contact path without claiming that places are available.

## Pilot operations

No automatic exchange between CMS, booking service, till or voucher system is
assumed. Confirm the current voucher process before promising redemption.
Use the same live roster for staff, phone and public reservations. Cap places
at the lower of the session and confirmed staffing limits. Subtract active
holds, commitments and walk-in allocation without counting any place twice.
Confirm a whole party atomically. Record authorised changes with an actor and
reason. If capacity falls below commitments, stop sales and escalate to staff.

On closure, block bookings first, update the CMS notice, then reconcile the
affected list against notifications and phone follow-up. If the booking tool
is down, publish a warning immediately, escalate and reconcile at recovery.
Keep booking, attendance, payment and notification outcomes separate.

## Acceptance scenarios for a provider demonstration

Use synthetic bookings. No real purchases, messages or account access.

| ID | Trial | Required outcome |
|---|---|---|
| S1 | Two parties request the final place, one via staff | Exactly one confirmation in each of 20 paired valid trials. Reject oversized groups. Free abandoned holds within one minute of expiry |
| S2 | Later only. Checkout times out, a successful payment arrives late, then repeats | One recorded payment. Confirm only if capacity is still secured. Otherwise flag for reconciliation or refund and alert staff |
| S3 | Later only. A voucher is presented online and at the till at once | Only one redemption succeeds. If coordination is unsupported, keep redemption at the till unless this disqualifies the option |
| S4 | Staff close a session | Block bookings within one minute of closure. Track every contact as pending, sent, failed or phoned until resolved. Later test refunds and credits |
| S5 | Staff publish an incorrect programme or leave the club | Second administrator restores the previous version within ten minutes, revokes access and retains a change record. Demonstrate a club-controlled export and recovery |
| S6 | Provider unavailable or visitor needs assistance | Keep the club contact visible. No false confirmation or online declaration fields |
| S7 | Only instructor cancels | Duty lead closes the session from a phone within three minutes and obtains the affected list |
| S8 | Connectivity fails | Check in from a dated roster, avoid offline reservations and reconcile once online |
| S9 | Staff take simultaneous phone bookings | No excess bookings. Each accepted entry identifies the staff account |
| S10 | Programme review overdue | Reminder reaches the owner and last-confirmed date stays visible |
| S11 | Competition overlaps a session | Resolve the conflict before publishing availability |
| S12 | Confirmation bounces | Staff see a reported failure. Visitor has an on-screen reference even if email never arrives |
| S13 | Keyboard and screen reader trial | A visitor books and cancels without assistance or blocking errors |
| S14 | Visitor crosses a daylight saving boundary | Session and confirmation both show the same Brisbane time |
| S15 | Deletion request | Apply approved retention rules, log the outcome and remove or anonymise eligible records on time |
| S16 | Supplier suspends service | Open a club-held export and find an independent contact path |
| S17 | Visitor tries to add sensitive notes | No public free text on pilot form. Staff can remove accidental private entries |
| S18 | Repeated invalid reservations | Agreed verification or rate limits prevent one tester exhausting capacity. Legitimate bookings still work |

For in-person settlement, demonstrate that a spent single-use voucher cannot
be accepted twice using a vendor-approved test record. Never copy live codes.

A browser
return, voucher entry or sent email alone cannot confirm a booking. Agree a
named staff escalation owner for exceptions. Verify data minimisation, retention,
access separation, account recovery and deletion before processing real data.
