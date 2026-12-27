# Architecture options for club review

Status: proposal D09. No platform or vendor selected. See [requirements](REQUIREMENTS.md).

## Recommendation

Start with club-editable public content and a separate booking service if
online reservations are required. Trial managed products against the same
scenarios before funding custom integration. Keep the tagged recovery available
for comparison. Existing Cloudflare files do not determine the hosting choice.

| Option | Why consider it | Main trade-off | Evidence needed |
|---|---|---|---|
| A. Managed CMS and hosted booking service linked from the site | Editors own pages while booking staff use a dedicated roster. Public content can launch first | Two admin tools, possible duplicated event information and provider limits | Demonstrate staff workflow, accessible mobile checkout, closure updates, export and voucher handling |
| B. Managed WordPress with booking extensions | A single editorial and booking interface may suit staff | Extension maintenance, upgrade compatibility and dependence on plugins | Demonstrate restore, role separation, concurrent reservations and supported till integration. The preserved HTML is not a WordPress installation |
| C. CMS with a custom booking application and relational database | Club-specific allocation or reconciliation can be built if managed products fail | Club must fund maintenance, incident response, backups and support | Identify an essential unmet requirement, confirm provider interfaces and compare ongoing support costs |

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
| Card payments and refunds | Payment provider | Hosted checkout and verified references for reconciliation. Keep card details out of club systems |
| Voucher value | Existing voucher and till system, subject to confirmation | Keep existing purchase destination. No second balance ledger or online redemption promise without vendor evidence |

For an informational release, staff own the calendar and reconcile phone and
email enquiries manually. Before switching, reconcile cross-over bookings,
assign stable session IDs and agree when the booking service becomes authoritative.
Never operate two independent availability lists. A public calendar failure
must offer a contact path without claiming that places are available.

## Acceptance scenarios for a provider demonstration

Use synthetic bookings. No real purchases, messages or account access.

| ID | Trial | Required outcome |
|---|---|---|
| S1 | Two parties request the final place, one via staff | At most one confirmation. An abandoned hold releases capacity after the agreed timeout |
| S2 | Checkout times out, a successful payment arrives late, then repeats | One recorded payment. Confirm only if capacity is still secured. Otherwise flag for reconciliation or refund and alert staff |
| S3 | A voucher is presented online and at the till at once | Only one redemption succeeds. If coordination is unsupported, keep redemption at the till unless this disqualifies the option |
| S4 | A closure affects paid, unpaid and voucher bookings | Stop sales, show closure, list affected bookings privately and track rebooking, credit or refund and notification failures |
| S5 | Staff publish an incorrect programme or leave the club | Restore the previous version, revoke access and retain a change record. Demonstrate a club-controlled export and recovery |
| S6 | A visitor declines a required declaration or the provider is unavailable | No false confirmation or unsupported eligibility decision. Give the approved contact route and avoid collecting unnecessary data |

Assess booking status separately from payment and notification status. A browser
return, voucher entry or sent email alone cannot confirm a booking. Agree a
named staff escalation owner for exceptions. Verify data minimisation, retention,
access separation, account recovery and deletion before processing real data.
