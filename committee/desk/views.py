"""Local committee desk. Keep staff cookies off the recovered site's origin."""
import io
import json
import secrets
from uuid import uuid4
import re

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.http import Http404, HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET
from pypdf import PdfReader

from .models import Revision
from .public import DOCS, PAGES, current, page

User = get_user_model()


def separate_hosts(get_response):
    def handle(request):
        host = request.get_host().split(":")[0]
        staff = request.path.startswith("/committee/")
        if request.path != "/club-logo.png" and (host == "localhost") != staff:
            return HttpResponse("Use the separate local address for this page.", status=404)
        response = get_response(request)
        if staff:
            response["Cache-Control"] = "no-store"
            response["Referrer-Policy"] = "same-origin"
            response["Content-Security-Policy"] = "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; form-action 'self'"
        return response
    return handle


def setup(request):
    if User.objects.exists():
        return redirect(settings.LOGIN_URL)
    if not secrets.compare_digest(request.GET.get("key", ""), settings.START_KEY):
        return HttpResponseForbidden("Open the first-time setup link from the local launcher.")
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            if User.objects.exists():
                return redirect(settings.LOGIN_URL)
            u = form.save(commit=False)
            u.is_superuser = True
            u.save()
        login(request, u)
        return redirect("/committee/")
    return render(request, "account.html", {"form": form, "first": True})


@login_required
def team(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    form = UserCreationForm(request.POST or None)
    if request.method == "POST":
        if "toggle" in request.POST:
            user = get_object_or_404(User, pk=request.POST["toggle"], is_superuser=False)
            user.is_active = not user.is_active
            if not user.is_active:
                from django.contrib.sessions.models import Session
                for session in Session.objects.all():
                    if session.get_decoded().get("_auth_user_id") == str(user.pk):
                        session.delete()
            user.save()
            return redirect("/committee/team/")
        if form.is_valid():
            form.save()
            messages.success(request, "Editor added. They can change their password after signing in.")
            return redirect("/committee/team/")
    return render(request, "account.html", {"form": form, "team": User.objects.order_by("username")})


def latest(key):
    return Revision.objects.filter(key=key).defer("pdf").first()


@login_required
@require_GET
def desk(request):
    live = current()
    recent = Revision.objects.defer("pdf")
    return render(request, "desk.html", {
        "pages": PAGES, "files": DOCS, "recent": recent.filter(live=True)[:30], "notice": live.get("notice"),
        "issues": [v for k,v in live.items() if k.startswith("issue:")],
        "drafts": recent.filter(live=False),
    })


def pdf_bytes(upload):
    if not upload or upload.size > 12 * 1024 * 1024:
        raise ValueError("Choose a PDF no larger than 12 MB.")
    data = upload.read()
    try:
        if not data.startswith(b"%PDF-"):
            raise ValueError()
        doc = PdfReader(io.BytesIO(data), strict=True)
        if doc.is_encrypted or len(doc.pages) < 1:
            raise ValueError()
    except Exception:
        raise ValueError("Choose a readable, unencrypted PDF with at least one page.") from None
    return data


@login_required
def edit(request):
    key = request.GET.get("key", "notice")
    kind, _, name = key.partition(":")
    existing_issue = re.fullmatch(r"issue:[a-f0-9]{32}", key) and latest(key)
    if key not in ("notice", "issue") and not (existing_issue or kind == "page" and name in PAGES or kind == "file" and name in DOCS):
        raise Http404
    old = latest(key)
    version = str(old.pk) if old else "0"
    old = None if old and old.withdrawn else old
    title = PAGES.get(name) or (old.title if old else name if kind == "file" else "")
    body = old.body if old else ""
    values = json.loads(body) if body and kind == "page" else {}
    blocks = page(name)[1] if kind == "page" else {}
    error = ""
    if request.method == "POST":
        if request.POST.get("version") != version:
            return HttpResponse("Another edit was saved. Reopen this item before saving.", status=409)
        try:
            data = None
            if kind in ("notice", "issue", "file"):
                title = request.POST.get("title", "").strip()
                if not 1 <= len(title) <= 160:
                    raise ValueError("Enter a title of up to 160 characters.")
            if kind == "notice":
                body = request.POST.get("body", "").strip()
                if not 1 <= len(body) <= 1200:
                    raise ValueError("Enter a notice of up to 1,200 characters.")
            elif kind == "page":
                values = {pos: request.POST.get(pos, original).strip() for pos, (_,original) in blocks.items()}
                if not values or any(not v or len(v)>5000 for v in values.values()):
                    raise ValueError("Keep each section between 1 and 5,000 characters.")
                body = json.dumps({k:v for k,v in values.items() if v!=blocks[k][1]})
            else:
                data = pdf_bytes(request.FILES.get("pdf"))
            with transaction.atomic():
                if str(Revision.objects.filter(key=key).values_list("pk",flat=True).first() or 0)!=version:
                    return HttpResponse("Another editor saved first. Reload before continuing.",status=409)
                r = Revision.objects.create(key="issue:"+uuid4().hex if key=="issue" else key,
                                            title=title, body=body, pdf=data, author=request.user.username)
            return redirect(review, pk=r.pk)
        except ValueError as exc:
            error = str(exc)
    fields = [(pos, tag, values.get(pos, text)) for pos,(tag,text) in blocks.items()]
    return render(request, "edit.html", dict(kind=kind, title=title, body=body,
                                            fields=fields, version=version, error=error))


@login_required
def review(request, pk):
    item = get_object_or_404(Revision, pk=pk)
    kind, _, name = item.key.partition(":")
    last = latest(item.key)
    active = current().get(item.key)
    if request.method == "POST":
        action = request.POST.get("action")
        with transaction.atomic():
            check = latest(item.key)
            if str(check.pk) != request.POST.get("version"):
                return HttpResponse("This item changed. Refresh before continuing.", status=409)
            if action == "discard" and not item.live:
                item.delete()
            elif action == "withdraw" and active == item:
                Revision.objects.create(key=item.key, title=item.title, withdrawn=True,
                                        live=True, author=request.user.username)
            elif action == "publish" and not item.withdrawn:
                if not item.live and item != check:
                    return HttpResponse("A newer version exists. Review it before publishing.",status=409)
                if not item.live:
                    item.delete()
                Revision.objects.create(key=item.key, title=item.title, body=item.body,
                                        pdf=item.pdf, live=True, author=request.user.username)
            else:
                return HttpResponse("Invalid action",status=400)
        messages.success(request, {"discard":"Draft discarded.", "withdraw":"Removed from the local site.",
                                  "publish":"Published to the local website."}[action])
        return redirect("/committee/")
    changes = []
    if kind == "page" and not item.withdrawn:
        new = json.loads(item.body)
        prior = json.loads(active.body) if active and active != item else {}
        for pos, (_, text) in page(name)[1].items():
            if new.get(pos,text) != prior.get(pos,text):
                changes.append((prior.get(pos,text), new.get(pos,text)))
    return render(request, "review.html", dict(item=item, active=item==active, changes=changes,
                  history=Revision.objects.filter(key=item.key).defer("pdf")[:30],
                  kind=kind, version=last.pk))


@login_required
def download(request, pk):
    item = get_object_or_404(Revision, pk=pk, pdf__isnull=False)
    response = HttpResponse(bytes(item.pdf),content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="review-{pk}.pdf"'
    return response
