# Committee website | Local trial

This version runs on one computer. No member database or online booking service
is involved. Changes appear only in the local preview. No hosting is configured.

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

1. In **Team**, the administrator can add individual editors and disable their
   access. Editors can review and publish all drafts. Give each person a unique
   temporary password privately and have them change it using **Password**.
   This trial does not support remote access, email invitations or MFA.
2. **Write notice** publishes one announcement across the site. Open its
   current version to remove it. There is no automatic expiry.
3. **Website information** edits text in 12 key pages, including Home, Saturday
   practice, Contact and the programme. The fields follow the page in order.
   Linked text, header, footer and formatting remain protected. A paragraph
   with different styles may appear as multiple fields.
4. **Upload newsletter** takes an issue name and a public PDF up to 12 MB.
   The most recently published issue becomes the main newsletter download.
   Earlier published issues and the previous reference issue remain linked.
   Replacing or restoring an issue brings it to the front.
5. **Forms & programmes** replaces the download behind an existing link.
   Its original URL and link wording stay intact in the reference copy.
   Check year-specific public labels before using any replacement.
6. **Save draft & review** opens the text comparison or PDF download. Check
   the content, then use **Publish to local site**. Refresh the public tab.
   **Recent activity** and **Version history** provide access to prior versions.
   Removing an override restores the original page or file. Published files
   may remain accessible at older URLs. Upload only approved public material.
   PDF structure checks do not replace a content or malware review.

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
body text and the active navigation item. The committee interface is unchanged.

Local Chromium checks covered Home, Contact, Newsletter, Saturday practice,
Membership Forms, History and New Shooters at 320, 390, 768, 1024 and 1280px
with external requests blocked. No horizontal page overflow was observed.
Both carousel slides fit and the mobile menu opened at 390px. The committee
suite passed nine tests. Independent workflow review is still due.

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
