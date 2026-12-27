"""Serve the recovered files read-only, layering published committee revisions on top."""
from functools import lru_cache
from html import escape, unescape
from html.parser import HTMLParser
import json
from hashlib import sha256
from pathlib import Path
import re

from django.conf import settings
from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from django.views.static import serve
from .models import Revision
from .structured import shared, FILES, managed
from django.utils.text import slugify

SITE = settings.SITE
LOGO = "/wp-content/uploads/2023/10/GCGClogo-203x300.jpg"
ISSUE = "/wp-content/uploads/2025/12/December2025-January2026Newsletter.pdf"
PAGES = {
    "home": "Home", "practicevisitors": "Saturday practice & visitors",
    "membersonlypractice": "Members’ practice", "new-shooters": "New shooters",
    "coaching": "Coaching", "2023-corporate": "Corporate events",
    "membership-forms": "Membership forms", "club-shooting-programme": "Club programme",
    "contact": "Contact",
    "volunteers": "Volunteers", "about-us": "About us", "history": "History",
}
ROUTES = {("/" if k == "home" else f"/{k}/"): k for k in PAGES}
DOCS = {p.name: "/" + p.relative_to(SITE).as_posix() for p in SITE.rglob("*.pdf")
        if p.name in {"GCCTC-MembershipNewMember2026.pdf", "GCCTC_MembershipRenewal2026.pdf",
                      "GCCTCQSCAaffilaitedmembership2024.pdf", "QCTAPROGRAMBOOKDETAILS-2024.pdf"}}


def current():
    result = {}
    for r in Revision.objects.filter(live=True).defer("pdf"):
        result.setdefault(r.key, r)
    return {k: v for k, v in result.items() if not v.withdrawn}


class Blocks(HTMLParser):
    """Locate text nodes without serialising or modifying surrounding theme markup."""
    def __init__(self, source):
        super().__init__()
        self.offsets = [0] + [m.end() for m in re.finditer("\n", source)]
        self.items = {}
        self.active = False
        self.tag = None
        self.skip = False
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        ident = dict(attrs).get("id")
        if ident in ("main", "footer"):
            self.active = ident == "main"
        if tag in ("script", "style", "a", "button"):
            self.skip = True
        if tag in ("p", "h1", "h2", "h3", "h4", "li", "td", "th"):
            self.tag = tag

    def handle_endtag(self, tag):
        if tag in ("script", "style", "a", "button"):
            self.skip = False
        if tag == self.tag:
            self.tag = None

    def handle_data(self, data):
        if self.active and self.tag and not self.skip and data.strip():
            line, col = self.getpos()
            start = self.offsets[line - 1] + col
            self.items[str(start)] = (self.tag, data.strip())


@lru_cache(maxsize=20)
def page(slug):
    source = (SITE / ("" if slug == "home" else slug) / "index.html").read_text(encoding="utf8")
    # Bind offsets to this template so a later rebuild cannot misplace saved text.
    prefix = sha256(source.encode()).hexdigest()[:16] + "-"
    return source, {prefix + k: v for k, v in Blocks(source).items.items()}


class TemplateMismatch(Exception):
    pass


def mismatches():
    return {r.key for r in Revision.objects.filter(key__startswith="page:").defer("pdf")
            if r.body and json.loads(r.body).keys() - page(r.key.split(":")[1])[1].keys()}


def issues_for(published):
    return sorted((v for k,v in published.items() if k.startswith("issue:")),
                  key=lambda r:r.issue_month, reverse=True)


def apply_copy(slug, revision):
    source, blocks = page(slug)
    values = json.loads(revision.body)
    if values.keys() - blocks.keys():
        raise TemplateMismatch(slug)
    for pos in reversed(blocks):
        if pos not in values or managed(slug,blocks[pos][1]):
            continue
        start = int(pos.split("-")[1])
        end = source.index("<", start)
        raw = source[start:end]
        if unescape(raw).strip() != blocks[pos][1]:
            raise ValueError("Page source has changed")
        replacement = escape(values[pos]).replace("\n", "<br>")
        source = source[:start] + raw.replace(raw.strip(), replacement) + source[end:]
    return source


def search_text(source):
    segment = re.split(r"""<div[^>]+id=['"]main['"]""", source, maxsplit=1)[-1]
    segment = re.split(r"""<div[^>]+id=['"]footer['"]""", segment, maxsplit=1)[0]
    segment = re.sub(r"<(script|style)\b.*?</\1>", "", segment, flags=re.S | re.I)
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", segment)).split())


def document_url(r):
    return f"/club-files/{r.pk}.pdf"


def render(source, route, published):
    slug = ROUTES.get(route)
    if slug and (revision := published.get("page:" + slug)):
        source = apply_copy(slug, revision)
    source = shared(source, route, published)
    source = source.replace(LOGO, "/club-logo.png")
    source = source.replace("</head>", '<link rel="stylesheet" href="/club.css">\n</head>', 1)
    source = re.sub(r'/wp-content/uploads/2023/10/cropped-logo_small-1-\d+x\d+\.png',
                    '/club-logo.png', source)
    for name, original in DOCS.items():
        if r := published.get("file:" + name):
            source = source.replace('href="' + original + '"', 'href="' + document_url(r) + '"')
            source = source.replace("href='" + original + "'", "href='" + document_url(r) + "'")
    if route == "/newsletter/":
        issues = issues_for(published)
        if issues:
            newer = [i for i in issues if i.issue_month >= "2026-01"]
            if newer:
                source = source.replace(ISSUE, document_url(newer[0]))
            def links(records):
                return "".join(f'<li><a href="{document_url(i)}">{escape(i.title)}</a></li>' for i in records)
            archive = f'<li><a href="{ISSUE}">December 2025 – January 2026</a></li>'
            label = escape(newer[0].title) if newer else "December 2025 – January 2026"
            source = source.replace("Click here for our lastest newsletter</p>",f"Latest issue · {label}</p>")
            source = source.replace("</main>", f'<h2>Newsletter archive</h2><ul>{links(newer)}{archive}{links(issues[len(newer):])}</ul></main>', 1)
    for filename, label in FILES.items():
        r = published.get("file:" + filename)
        href = document_url(r) if r else DOCS[filename]
        source = re.sub(r'<a href="' + re.escape(href) + r'"[^>]*>.*?</a>',
                        lambda _: f'<a class="club-download" href="{href}">{escape(r.title if r else label)}</a>',
                        source, flags=re.S)
    if route == "/newsletter/":
        source = re.sub(r'<img[^>]+NEWSLETTER-300x112.jpg[^>]*>', '<span class="club-download">Read newsletter</span>',source)
    if getattr(settings,"PRACTICE",False):
        source=re.sub(r"<body[^>]*>",lambda m:m[0]+'<div style="background:#ffdf77;color:#112746;text-align:center;padding:6px">Practice site · Fictional updates only</div>',source,1)
    if notice := published.get("notice"):
        banner = ('<aside style="background:#163765;color:white;padding:16px 0;overflow-wrap:anywhere">'
                  '<div class="container"><b style="color:#ffdc56">' + escape(notice.title) +
                  '</b><div style="white-space:pre-line">' + escape(notice.body) + '</div></div></aside>')
        source = re.sub(r"""<div\s+id=['"]main['"][^>]*>""", lambda m: m[0] + banner, source, count=1)
    return source


def public(request, path=""):
    try:
        return serve_public(request,path)
    except TemplateMismatch:
        return HttpResponse("Page temporarily unavailable. Committee review required.",status=503)


def serve_public(request, path):
    if path == "club.css":
        return FileResponse((settings.ROOT / path).open("rb"), content_type="text/css")
    if path == "club-logo.png":
        return FileResponse((settings.ROOT / "crest.png").open("rb"), content_type="image/png")
    if match := re.fullmatch(r"club-files/(\d{1,14})\.pdf", path):
        r = Revision.objects.filter(pk=int(match[1]), live=True, pdf__isnull=False).first()
        if not r or r.key not in current():
            raise Http404
        response = HttpResponse(bytes(r.pdf), content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{slugify(r.title) or r.pk}.pdf"'
        return response
    if path == "assets/search-index.json":
        published = current()
        pages = json.loads((SITE / path).read_bytes())
        for item in pages:
            slug = ROUTES.get(item["url"])
            if slug and (candidate:=published.get("page:"+slug)) and json.loads(candidate.body).keys()-page(slug)[1].keys():
                item.update(title="",text="")
                continue
            if slug and (r := published.get("page:" + slug)):
                item["text"] = search_text(apply_copy(slug, r))
            if "details" in published or "programme" in published or slug in ("club-shooting-programme","contact","2023-corporate"):
                route = item["url"]
                if slug or route == "/2023-corporate/":
                    base = apply_copy(slug,r) if slug and (r:=published.get("page:"+slug)) else page(slug)[0]
                    item["text"] = search_text(shared(base,route,published))
            if item["url"] == "/newsletter/":
                item["text"] += " " + " ".join(v.title for k,v in published.items() if k.startswith("issue:"))
            if item["url"] == "/" and "notice" in published:
                item["text"] += " " + published["notice"].title + " " + published["notice"].body
        return JsonResponse([p for p in pages if p["title"]], safe=False)
    if "\\" in path or ".." in Path(path).parts or ":" in path:
        raise Http404
    target = (SITE / path).resolve()
    if not target.is_relative_to(SITE):
        raise Http404
    if target.is_dir():
        if path and not path.endswith("/"):
            from django.http import HttpResponseRedirect
            return HttpResponseRedirect(request.path + "/" + ("?" + request.GET.urlencode() if request.GET else ""))
        target /= "index.html"
    if not target.is_file():
        return HttpResponse(render((SITE / "404.html").read_text(encoding="utf8"), "", current()), status=404)
    if target.suffix != ".html":
        return serve(request, path, document_root=SITE)
    route = "/" + target.relative_to(SITE).as_posix().removesuffix("index.html")
    return HttpResponse(render(target.read_text(encoding="utf8"), route, current()))
