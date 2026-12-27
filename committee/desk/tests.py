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
            {"version":"0","title":"Test","pdf":SimpleUploadedFile("fake.pdf",b"not a PDF")})
        self.assertContains(response,"unencrypted PDF")
        self.assertFalse(Revision.objects.exists())

    def test_page_updates_search_and_concurrency(self):
        for slug in PAGES:
            key = "page:"+slug
            pos = next(iter(page(slug)[1]))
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
