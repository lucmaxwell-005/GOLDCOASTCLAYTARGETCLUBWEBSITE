# Committee website | Local trial

This version runs on one computer. No member database or online booking service
is involved. Changes appear only in the local preview. No hosting is configured.

For the supervised trial use **Start Meeting.cmd** and [the meeting guide](MEETING.md).
This uses port 4182, separate cookies and work/meeting. The regular prototype
below uses port 4181. Keep both private. Back up existing trial data privately
before upgrading. Migration 0003 stores prior document labels in legacy_title
and resets public buttons to standard names. Check replacements before reuse.

## Start on Lucas's PC

Double-click **Start Club.cmd** from the project folder. Leave the window open.
The browser opens first-time setup, or sign-in if an account already exists.
If the server is already running, use the links below. Stop it with Ctrl+C
from its terminal before starting another instance.

- Public view: http://127.0.0.1:4181/
- Committee desk: http://localhost:4181/committee/
- First setup only: open the private file work/committee/open.html on this PC
  and select **Open committee workspace**. It is refreshed on each start.
  Keep the setup link private. Choose a unique local account and password.

Use these exact addresses. The separate hostnames keep the committee session
away from scripts on the recovered public pages. Public pages retain external
services such as Facebook and their original links. The setup link expires
after the first account is created or when the server restarts.

## Committee tasks

1. **Team** lets an administrator create editors or a second trusted administrator,
   disable editors and reset another user's password. Each person changes their own
   password under **Password**. Use test accounts only. No public access or MFA.
2. **Edit club details** changes the public contact, phone, email, map address,
   captains and practice hours. Leave hours blank to keep the base copy. Check
   Contact, Corporate, New Shooters and both practice pages after a change.
   The supplied details are historical. Verify them before any release.
3. **Manage events** opens the recovered programme as rows. Filter by month name, date or
   title. Expand a row to edit, mark cancelled or tick Delete. Copy a year into
   an unused year. The same weekday occurrence is used, falling back to the last
   when a fifth is missing. Check holidays, duplicate dates and cancellations before
   saving. Dates sort on save. Up to 300 rows. No dates are confirmed by copying.
4. **Write notice** posts one site-wide message. Remove it manually when it expires.
   Use **Website information** for other text. Clearing a field removes its text.
5. **Upload newsletter** requires an issue name, issue month and public PDF
   up to 25 MB. The newest month leads. Ties use publication order. Legacy
   uploads without a month appear last and prompt a correction. The original
   December 2025 to January 2026 edition counts as January 2026.
   **Forms & programmes** changes the PDF and public link label.
   Never upload completed forms. PDF parsing is not a malware scan.
6. **Save draft & review** then **Preview page** for a static page view without
   scripts or working links. Download PDFs separately to check contents.
   Editing starts from published content. Open a draft explicitly to continue it.
   Review differences before confirming an older draft. It replaces the whole item.
7. **Publish to local site** and refresh the public page. Use **Undo last publication**
   on the dashboard, **Undo this change** in Recent activity or **Version history** later. Old published
   documents may remain reachable by direct URL. After a template warning,
   stop editing that page and restore its previous source before reconciling data.

## Review checkpoint

Follow-up to 8c677fa. Use synthetic data to check the seven tasks above.
The original artwork remains in committee/club-logo.png. The public and desk
headers now serve a 288px derivative. Newsletter and document links use text.
The shared details form targets the original markup. Independently check
overlap with previously published prose edits, old event dates, simultaneous
drafts, preview fidelity, and the 25 MB boundary. No production approval.

## Technical handover

For a new checkout, use Python 3.12 in a virtual environment. Install with
`python -m pip install -r committee/requirements.txt` then run
`python committee/start.py`. The launcher migrates SQLite at start.
The original machine uses a local package directory under work/committee-deps.
Run `python committee/manage.py test desk` from the root for isolated tests.
The original static preview and verification commands still target site/ only.

### Visual review

The Django edition serves committee/club.css after the original theme styles.
Compare it with 1e368bd for visual changes and with the preservation tag for
public functionality. The crest, photographs, menu structure and wording from
1e368bd are retained. Check both slides, the voucher link, keyboard focus,
body text and the active navigation item. Check the practice label on both views in meeting mode.

Local Chromium checks covered Home, Contact, Newsletter, Saturday practice,
Membership Forms, History and New Shooters at 320, 390, 768, 1024 and 1280px
with external requests blocked. No horizontal page overflow was observed.
Both carousel slides fit and the mobile menu opened at 390px. The committee
suite now includes regression tests for continued drafts, conflicts,
withdrawals, shared hours and issue order. A focused independent recheck is due.

For a disposable review, point CLUB_DATA to a new private temporary directory
and set CLUB_NO_BROWSER=1 before running committee/start.py. Use that directory's
open.html for first setup. Do not share the setup URL or any stored data.

The Django trial reads site/ without overwriting it. The new header and icon
use the transparent Im2 artwork extracted from the supplied Stubby Cool PDF
and converted to PNG. The complete print artwork stays outside the repository.
New data lives in work/committee/club.sqlite3, including users, revision
history and PDFs. Stop the server before privately backing up this directory.
Never commit it. Keep work/committee/secret private and exclude open.html
from backups. Reset a local password with `python committee/manage.py changepassword USERNAME`.

Text offsets are keyed to a digest of each recovered page. Reconcile any source
change with existing edits before switching templates. This server binds to
loopback only. Do not expose it or publish the workspace. A hosted version needs
separate approval, production authentication and recovery, HTTPS, private
backups, upload protections, concurrency and access review, and a hosting plan.
Previously recorded limits on WordPress functions, comments, maps and external
services still apply. Booking, payments and other extras are deferred.
