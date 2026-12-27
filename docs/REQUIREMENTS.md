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
| R04 | Visitors want Come and Try reservations. Staff currently take enquiries manually | Only open after R08 confirmation. For a synthetic four-place session, a group of three leaves one place. A competing group of two cannot overbook it. Staff-entered commitments consume the same capacity | Confirm slot length, capacity, group limits, cutoff, cancellations, walk-ins and staff coverage |
| R05 | Staff need daily attendance and closure handling | Staff see only authorised attendance information, close a session, identify affected parties and track unsuccessful notifications without publishing participant details | Confirm roles, notification channels, rescheduling and retention |
| R06 | Visitors need a clear payment and voucher process. Till integration is unverified | In an authorised test environment, duplicate payment confirmation does not duplicate a booking. A voucher cannot be spent twice. Staff can reconcile a cancellation | Confirm payment methods, merchant ownership, refunds and vendor support for online and till redemption |
| R07 | Coaching and corporate groups may need separate workflows. See /coaching/ and /2023-corporate/ | A group can request a quote without a confirmed reservation. A coaching enquiry can be handled without requiring payment | Agree instant booking versus enquiry, staffing, group pricing and deposits |
| R08 | Confirm staff before opening bookings | Draft sessions stay closed until a coordinator confirms supervision and checks shared grounds | Operations sets limits and confirmation deadline |
| R09 | Publish closures once in the CMS | One edit updates Home, calendar and affected event without cancelling unrelated sessions | Duty lead sets authority and notice deadline |
| R10 | Keep information current | Each fee, hours and programme entry has an owner, review reminder and public last-confirmed date | Editor agrees cadence and backup |
| R11 | Route enquiries to a club mailbox | Both designated staff can respond without sharing a login | Secretary confirms coverage |
| R12 | Check in offline | Staff can use a minimal dated roster and reconcile attendance after reconnection | Operations sets list custody and disposal |
| R13 | Show approved arrival instructions | Same preparation guidance appears before booking and in confirmation | Range officers approve wording, including arrangements for juniors |
| R14 | Retain competition entry routes | Confirmed competition links open the correct external event | Competition coordinator verifies LiveScores and association links |
| R15 | Optional Facebook notices | Staff know who mirrors changes and where the authoritative update lives | Committee decides whether to cross-post |

## Proposed sequence and decisions

Start with the [seven committee questions](COMMITTEE.pdf). Record decisions privately.
Historical pages and the December 2025 to January 2026 newsletter suggest
volunteer-dependent hours, Saturday conflicts and external nominations. Membership
forms mention card payments. Reconfirm all current processes with the club.

- **Release 1** includes R01–R03, R07 enquiries, R09–R11, R13–R14 and the
  existing voucher purchase link. Confirm ownership, current content, photo use,
  historical routes, accessibility and restore procedures before launch.
- **Pilot** adds R04, R05 attendance and closure handling, R08 and R12 for Come
  and Try only. Staff log telephone bookings first. Public access requires a
  separate go-ahead. Set workload and no-show limits before testing. Compare
  volunteer minutes with the manual baseline over a proposed four to six
  sessions. Pause for any overbooking or unconfirmed staffing. If demand is
  low or weekly cover fails, retain enquiries.
- **Later** consider R06 online payments, refunds and voucher redemption only
  after provider confirmation and reconciliation trials. Decide R15 separately.

Before a pilot, operations must define a place (participant or other unit),
session (fixed start or arrival window) and closure (site, range or session).
Agree how spectators, repeat visits, competitions, walk-ins, group enquiries,
late arrivals and cancellations affect capacity. Confirm who contacts affected
parties, who handles exceptions and how long private records and prints are kept.
Use one lead contact, minimum agreed contact details, party size and session.
Do not request declaration answers, ID uploads or participant medical details.
Staff handle the approved process in person. No automated eligibility decisions.

## Proposed quality targets

Use club-controlled accounts, two administrators, individual access and MFA.
Test restoring yesterday's content before launch and annually. Verify readable
exports before commitment and quarterly, subject to retention limits. Agree a
Saturday support contact and response time. Test the main content loading within
2.5 seconds on an agreed mobile connection and target WCAG 2.2 AA throughout.
A volunteer should publish a closure from a phone within three minutes after
one demonstration. These are trial targets, not compliance findings.

Across releases, test keyboard access, labelled forms and error recovery,
mobile navigation, a real phone, Safari and Firefox. Map each legacy URL to
retained content, an approved redirect or a documented exception. Verify PDF
destinations, navigation and recovery from a failed content update before release.
