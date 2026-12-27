# Club website requirements for review

The club has approved preservation and this planning phase. The features below
are proposals from initial stakeholder feedback and public-site evidence.
One response cannot settle committee policy. Keep correspondence, price quotes,
member records and credentials outside Git. Use synthetic examples for reviews.

## Evidence and boundaries

Use tag `preservation-reference-2026-12` for the recovered public experience.
It documents past content rather than current availability, fees or eligibility.
See [handover](HANDOVER.md) for recovery gaps and pre-launch work.
Do not import private records from a host backup into a development system.
Inventory existing commitments privately before any booking cutover.

## Proposed delivery order

| ID | User need and evidence | Acceptance example | Decision needed |
|---|---|---|---|
| R01 | Visitors need current session times, eligibility information, fees and contact options. See /new-shooters/ and /practicevisitors/ | A phone visitor can distinguish member practice, visitor practice and Come and Try, see the next approved session or closure and find a contact when dates are unknown | Club nominates an owner and approves current information |
| R02 | Staff want to update pages, notices, forms and newsletters. See /membership-forms/ and /newsletter/ | An authorised editor previews and publishes a replacement PDF, restores the prior version and verifies both historical and current links. Public visitors cannot edit | Approve publishing roles and whether membership remains download and in-person processing |
| R03 | Members want a current calendar. See /club-shooting-programme/ | A cancelled event is marked consistently on its page and calendar in Brisbane local time. An informational event cannot accidentally reserve a place | Decide who maintains closures and whether external calendar sync is needed |
| R04 | Visitors want Come and Try reservations. Staff currently take enquiries manually | For a synthetic four-place session, a group of three leaves one place. A competing group of two cannot overbook it. Staff-entered commitments consume the same capacity | Confirm slot length, capacity, group limits, cutoff, cancellations, walk-ins and staff coverage |
| R05 | Staff need daily attendance and closure handling | Staff see only authorised attendance information, close a session, identify affected parties and track unsuccessful notifications without publishing participant details | Confirm roles, notification channels, rescheduling and retention |
| R06 | Visitors may need to pay or redeem existing VoucherCart vouchers linked to the till | In an authorised test environment, duplicate payment confirmation does not duplicate a booking. A voucher cannot be spent twice. Staff can reconcile a cancellation | Confirm payment methods, merchant ownership, refunds and vendor support for online and till redemption |
| R07 | Coaching and corporate groups may need separate workflows. See /coaching/ and /2023-corporate/ | A group can request a quote without a confirmed reservation. A coaching enquiry can be handled without requiring payment | Agree instant booking versus enquiry, staffing, group pricing and deposits |

**First proposed release** covers R01–R03, existing voucher purchase links and
clear manual enquiry routes. If online reservations are a launch condition,
include R04–R05 and any required parts of R06 before launch. Keep R07 enquiry
based until its rules are settled. No automatic membership renewal, member
portal, waitlist, two-way calendar sync or private data migration is assumed.

## Questions that change the design

1. Can information and calendar improvements launch independently of bookings?
2. Who can publish content, alter a booking, approve a refund and resolve a closure?
3. What participant declarations, age or supervision checks are club-approved?
   What can stay in person? Do not turn the questionnaire into an eligibility
   rule or collect declaration answers before approval.
4. Is voucher purchase alone sufficient initially? Must customers redeem online,
   combine tenders or present vouchers at the till? Who resolves disputes?
5. Which accounts does the club control, what support can volunteers provide,
   and what are the approved setup and annual operating budgets?

Across releases, test keyboard access, labelled forms and error recovery,
mobile navigation, a real phone, Safari and Firefox. Map each legacy URL to
retained content, an approved redirect or a documented exception. Verify PDF
destinations, navigation and recovery from a failed content update before release.
