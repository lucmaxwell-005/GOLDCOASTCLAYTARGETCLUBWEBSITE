"""End-to-end local publishing checks using an isolated Django test database."""
import io
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from pypdf import PdfWriter

from .models import Revision
from .public import DOCS, ISSUE, LOGO, PAGES, SITE, page


def sample():
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    buf = io.BytesIO()
    writer.write(buf)
    return SimpleUploadedFile("example.pdf", buf.getvalue(), content_type="application/pdf")


class DeskTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.editor = get_user_model().objects.create_user("test-editor")

    def setUp(self):
        self.staff = Client(HTTP_HOST="localhost:4181")
        self.staff.force_login(self.editor)
        self.web = Client(HTTP_HOST="127.0.0.1:4181")

    def draft(self, key, version=0, **fields):
        if key.startswith("issue"): fields.setdefault("month","2027-04")
        response = self.staff.post("/committee/edit/?key="+key, {"version":version, **fields})
        self.assertEqual(response.status_code, 302)
        return Revision.objects.first()

    def action(self, r, action):
        ver = Revision.objects.filter(key=r.key).first().pk
        response = self.staff.post(f"/committee/review/{r.pk}/", {"version":ver,"action":action})
        self.assertEqual(response.status_code,302)
        return Revision.objects.first()

    def test_original_routes_and_crest(self):
        for file in SITE.rglob("*.html"):
            path = "/" + file.relative_to(SITE).as_posix().removesuffix("index.html")
            response = self.web.get(path)
            self.assertContains(response,"/club-logo.png")
            self.assertContains(response,'href="/club.css"',count=1)
            self.assertNotContains(response,LOGO)
        for file in SITE.rglob("*.pdf"):
            response = self.web.get("/" + file.relative_to(SITE).as_posix())
            self.assertEqual(response.status_code,200)
            response.close()
        self.assertEqual(self.web.get("/archive/inventory.json").status_code,404)
        self.assertEqual(self.web.get("/work/committee/secret").status_code,404)
        css = self.web.get("/club.css")
        self.assertEqual(css.status_code, 200)
        self.assertEqual(css["Content-Type"], "text/css")
        css.close()

    def test_permissions(self):
        self.assertEqual(self.web.get("/committee/").status_code,404)
        self.assertEqual(self.staff.get("/committee/team/").status_code,403)
        self.staff.logout()
        self.assertEqual(self.staff.get("/committee/").status_code,302)
        self.assertEqual(self.staff.post("/committee/edit/?key=notice",{}).status_code,302)
        self.assertFalse(Revision.objects.exists())

    def test_notice_rollback_and_withdrawal(self):
        r = self.draft("notice",title="Weather notice",body="<b>Test</b>")
        self.assertNotContains(self.web.get("/"),"Weather notice")
        first = self.action(r,"publish")
        self.assertContains(self.web.get("/history/"),"&lt;b&gt;Test&lt;/b&gt;")
        self.action(self.draft("notice",first.pk,title="Another notice",body="Test"),"publish")
        self.assertNotContains(self.web.get("/"),"Weather notice")
        restored = self.action(first,"publish")
        self.assertContains(self.web.get("/"),"Weather notice")
        self.action(restored,"withdraw")
        self.assertNotContains(self.web.get("/"),"Weather notice")

    def test_issues(self):
        r = self.draft("issue",title="Test month",pdf=sample())
        self.assertEqual(self.web.get(f"/club-files/{r.pk}.pdf").status_code,404)
        self.assertNotContains(self.web.get("/newsletter/"),"Test month")
        issue = self.action(r,"publish")
        url = f"/club-files/{issue.pk}.pdf"
        self.assertContains(self.web.get("/newsletter/"),url,count=2)
        self.assertContains(self.web.get("/newsletter/"),ISSUE)
        self.assertTrue(self.web.get(url).content.startswith(b"%PDF"))
        self.action(issue,"withdraw")
        self.assertEqual(self.web.get(url).status_code,404)
        self.assertNotContains(self.web.get("/newsletter/"),"Test month")

    def test_replacement_and_original(self):
        name = "GCCTC_MembershipRenewal2026.pdf"
        r = self.action(self.draft("file:"+name,title="Renewal",pdf=sample()),"publish")
        self.assertContains(self.web.get("/membership-forms/"),f"/club-files/{r.pk}.pdf")
        self.assertEqual(self.web.get(DOCS[name]).status_code,200)
        self.action(r,"withdraw")
        self.assertContains(self.web.get("/membership-forms/"),DOCS[name])

    def test_invalid_upload(self):
        response = self.staff.post("/committee/edit/?key=issue",
            {"version":"0","title":"Test","month":"2027-04","pdf":SimpleUploadedFile("fake.pdf",b"not a PDF")})
        self.assertContains(response,"unencrypted PDF")
        self.assertFalse(Revision.objects.exists())

    def test_page_updates_search_and_concurrency(self):
        for slug in PAGES.keys()-{"club-shooting-programme"}:
            key = "page:"+slug
            from .structured import managed
            pos = next(k for k,(_,v) in page(slug)[1].items() if not managed(slug,v))
            change = {pos:"Sample unique "+slug}
            r = self.draft(key,**change)
            stale = self.staff.post("/committee/edit/?key="+key,{"version":"0", **change})
            self.assertEqual(stale.status_code,409)
            self.action(r,"publish")
            self.assertContains(self.web.get("/" if slug=="home" else "/"+slug+"/"),change[pos])
        self.assertContains(self.web.get("/assets/search-index.json"),"Sample unique coaching")
    def test_issue_replacement(self):
        published = self.action(self.draft("issue",title="Old edition",pdf=sample()),"publish")
        update = self.draft(published.key,published.pk,title="Revised edition",pdf=sample())
        self.assertNotContains(self.web.get("/newsletter/"),"Revised edition")
        self.action(update,"publish")
        self.assertContains(self.web.get("/newsletter/"),"Revised edition")
        self.assertNotContains(self.web.get("/newsletter/"),"Old edition")
        self.action(published,"publish")
        self.assertContains(self.web.get("/newsletter/"),"Old edition")

    def test_deactivation_revokes_editor_session(self):
        owner = get_user_model().objects.create_superuser("test-owner")
        client = Client(HTTP_HOST="localhost:4181")
        client.force_login(owner)
        self.assertEqual(self.staff.get("/committee/").status_code,200)
        client.post("/committee/team/", {"toggle":self.editor.pk})
        self.assertEqual(self.staff.get("/committee/").status_code,302)
        client.post("/committee/team/", {"toggle":self.editor.pk})
        self.assertEqual(self.staff.get("/committee/").status_code,302)

    def test_editor_drafts_and_stale_recovery(self):
        r = self.draft("notice",title="Unfinished",body="Private text")
        other = get_user_model().objects.create_user("other")
        self.staff.force_login(other)
        form=self.staff.get("/committee/edit/?key=notice")
        self.assertNotContains(form,"Private text")
        self.assertContains(form,"Draft by test-editor")
        self.action(self.draft("notice",r.pk,title="Public",body="Public text"),"publish")
        self.assertEqual(self.staff.post(f"/committee/review/{r.pk}/",{"version":Revision.objects.first().pk,"action":"publish"}).status_code,409)
        self.assertContains(self.staff.get(f"/committee/edit/?key=notice&resume={r.pk}"),"Private text")

    def test_mismatch_is_visible(self):
        Revision.objects.create(key="page:home",title="Home",body='{"old-template":"Keep me"}',live=True)
        self.assertEqual(self.web.get("/").status_code,503)
        self.assertContains(self.staff.get("/committee/"),"Template changed")

    def test_club_details(self):
        fields=dict(contact="Test Person",email="example@example.org",address="Test Street",
                    phone="00000000",visitors="Example hours",captains="Test Captain")
        self.action(self.draft("details",**fields),"publish")
        for route in ["/contact/","/2023-corporate/"]:
            response=self.web.get(route)
            self.assertContains(response,"Test Person")
            self.assertNotContains(response,"BradPark-300")
        self.assertContains(self.web.get("/"),"Test Captain")
        self.assertContains(self.web.get("/practicevisitors/"),"Example hours")

    def test_programme(self):
        fields={"form-TOTAL_FORMS":1,"form-INITIAL_FORMS":0,"form-0-date":"2027-01-10",
                "form-0-time":"9 am","form-0-title":"Example day","form-0-cancelled":"on"}
        self.action(self.draft("programme",**fields),"publish")
        response=self.web.get("/club-shooting-programme/")
        self.assertContains(response,"Example day")
        self.assertContains(response,"Cancelled")
        self.assertNotContains(response,"2023/24 GOLD")
        self.assertContains(self.web.get("/assets/search-index.json"),"Example day")

    def test_issue_order_and_download_name(self):
        latest=self.action(self.draft("issue",title="April issue",month="2027-04",pdf=sample()),"publish")
        self.action(self.draft("issue",title="March issue",month="2027-03",pdf=sample()),"publish")
        self.assertContains(self.web.get("/newsletter/"),"Latest issue · April issue")
        self.assertIn("april-issue.pdf",self.web.get(f"/club-files/{latest.pk}.pdf")["Content-Disposition"])

    def test_private_preview_and_undo(self):
        draft=self.draft("notice",title="Test preview",body="Preview only")
        path=f"/committee/preview/{draft.pk}/"
        self.assertContains(self.staff.get(path),"Preview only")
        self.assertIn("sandbox",self.staff.get(path)["Content-Security-Policy"])
        self.assertEqual(self.web.get(path).status_code,404)
        self.assertNotContains(self.web.get("/"),"Preview only")
        post=self.action(draft,"publish")
        self.staff.post("/committee/undo/",{"published":post.pk})
        self.assertNotContains(self.web.get("/"),"Preview only")

    def test_continued_programme_remembers_publication(self):
        a = {"form-TOTAL_FORMS":1, "form-INITIAL_FORMS":0, "form-0-date":"2027-01-10",
             "form-0-title":"First event"}
        draft = self.draft("programme", **a)
        other = Client(HTTP_HOST="localhost:4181")
        other.force_login(get_user_model().objects.create_user("colleague"))
        url = "/committee/edit/?key=programme"
        other.post(url, {**a, "version":draft.pk, "form-0-title":"Other event"})
        second = Revision.objects.first()
        other.post(f"/committee/review/{second.pk}/", {"version":second.pk,"action":"publish"})
        live = Revision.objects.first()
        response = self.staff.post(url+"&resume="+str(draft.pk), {**a,"version":live.pk})
        review = self.staff.get(response.url)
        self.assertContains(review, 'name="confirm"')
        self.assertContains(review, "Other event")
        self.assertEqual(self.staff.post(response.url, {"version":Revision.objects.first().pk,
                         "action":"publish"}).status_code,409)
        self.assertContains(self.web.get("/club-shooting-programme/"), "Other event")

    def test_conflicting_added_event_survives(self):
        fields = {"form-TOTAL_FORMS":1,"form-INITIAL_FORMS":0,"form-0-date":"2027-01-10",
                  "form-0-title":"Existing"}
        self.draft("programme", **fields)
        response = self.staff.post("/committee/edit/?key=programme",
            {**fields,"version":0,"form-0-title":"Unsaved addition"})
        self.assertContains(response,"Unsaved addition",status_code=409)
        self.assertEqual(Revision.objects.count(),1)

    def test_withdrawal_undo_survives_refresh_and_draft(self):
        live = self.action(self.draft("notice",title="Trial closure",body="Trial"),"publish")
        removed = self.action(live,"withdraw")
        self.staff.get("/committee/")
        self.draft("notice",removed.pk,title="Future notice",body="Test")
        self.assertContains(self.staff.get("/committee/"),"Undo last publication")
        self.staff.post("/committee/undo/",{"published":removed.pk})
        self.assertContains(self.web.get("/"),"Trial closure")

    def test_shared_hours_and_fixed_conditions(self):
        self.action(self.draft("details",contact="Test Role",phone="00000000",landline="00000001",
            email="trial@example.org",address="Trial Rd",captains="Example",
            visitors="Saturday noon",members="Tuesday mornings"),"publish")
        for slug in ("practicevisitors","new-shooters","contact","about-us"):
            self.assertContains(self.web.get("/"+slug+"/"),"Saturday noon")
        self.assertNotContains(self.staff.get("/committee/edit/?key=page:practicevisitors"),"Saturday Practice 1.")
        members = self.web.get("/membersonlypractice/")
        self.assertContains(members,"Tuesday mornings")
        self.assertContains(members,"appropriately licenced",count=2)
        self.assertContains(members,"Trap and Skeet")
        contact = self.web.get("/contact/")
        self.assertContains(contact,"00000001")
        self.assertContains(contact,"mailto:trial@example.org",count=1)
        self.assertNotContains(self.web.get("/2023-corporate/"),"CONTACT BRAD")

    def test_historical_issue_and_calendar(self):
        self.action(self.draft("issue",title="Old issue",month="2025-03",pdf=sample()),"publish")
        self.assertContains(self.web.get("/newsletter/"),"Latest issue · December 2025")
        programme = self.web.get("/club-shooting-programme/")
        self.assertContains(programme,"Sunday 14<sup>th</sup>")
        self.assertContains(programme,"Saturday 14<sup>th</sup>")
