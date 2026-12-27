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
from . import structured as st
from .public import mismatches, issues_for, apply_copy
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.views import PasswordChangeView
from django.utils.text import slugify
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
            response.setdefault("Referrer-Policy", "same-origin")
            if "Content-Security-Policy" not in response:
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
    if "reset" in request.GET:
        target = get_object_or_404(User, pk=request.GET["reset"])
        form = SetPasswordForm(target, request.POST or None)
        if request.method=="POST" and form.is_valid():
            form.save()
            messages.success(request,"Password reset.")
            return redirect("/committee/team/")
        return render(request,"account.html",{"form":form,"target":target})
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
            account = form.save(commit=False)
            account.is_superuser = request.POST.get("administrator")=="yes"
            account.save()
            messages.success(request, "Account added. They can change their password after signing in.")
            return redirect("/committee/team/")
    return render(request, "account.html", {"form": form, "team": User.objects.order_by("username")})


def latest(key):
    return Revision.objects.filter(key=key).defer("pdf").first()


@login_required
@require_GET
def desk(request):
    live = current()
    recent = Revision.objects.defer("pdf")
    undo = request.session.pop("undo", None)
    return render(request, "desk.html", {
        "undo":undo,
        "pages": {k:v for k,v in PAGES.items() if k!=st.PROGRAMME}, "files": st.FILES, "alerts":mismatches(), "recent": recent.filter(live=True)[:30], "notice": live.get("notice"),
        "issues": issues_for(live),
        "drafts": recent.filter(live=False),
    })


def conflict(request,key):
    return render(request,"conflict.html",{"latest":latest(key)},status=409)


class ChangePassword(PasswordChangeView):
    template_name = "account.html"
    success_url = "/committee/"

    def form_valid(self, form):
        result = super().form_valid(form)
        messages.success(self.request,"Password changed.")
        return result


def events_js(request):
    return HttpResponse((settings.ROOT/"events.js").read_bytes(),content_type="text/javascript")


def pdf_bytes(upload):
    if not upload or upload.size > 25 * 1024 * 1024:
        raise ValueError("Choose a PDF no larger than 25 MB.")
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
    if key=="page:"+st.PROGRAMME:
        key=kind="programme"
    existing_issue = re.fullmatch(r"issue:[a-f0-9]{32}", key) and latest(key)
    if key not in st.NAMES and key not in ("notice", "issue") and not (existing_issue or kind == "page" and name in PAGES or kind == "file" and name in DOCS):
        raise Http404
    old = latest(key)
    version = str(old.pk) if old else "0"
    draft = old if old and not old.live else None
    old = current().get(key)
    if "resume" in request.GET:
        old=get_object_or_404(Revision,key=key,pk=request.GET["resume"],live=False)
    if key in mismatches() and old and old.body and json.loads(old.body).keys()-page(name)[1].keys():
        return HttpResponse("Template changed. Restore the previous template before editing.",status=409)
    title = st.NAMES.get(key) or PAGES.get(name) or (old.title if old else st.FILES.get(name,""))
    body = old.body if old else ""
    values = json.loads(body) if body and kind == "page" else {}
    blocks = page(name)[1] if kind == "page" else {}
    structured = None
    month = request.POST.get("month", old.issue_month if old else "")
    if kind=="programme":
        previous=current().get("page:"+st.PROGRAMME)
        base=apply_copy(st.PROGRAMME,previous) if previous else page(st.PROGRAMME)[0]
        structured=st.Events(request.POST or None,initial=json.loads(body) if body else st.original_events(base))
    if kind=="details":
        structured=st.Details(request.POST or None,initial=json.loads(body) if body else st.defaults())
    error = ""
    if request.method == "POST":
        if request.POST.get("version") != version:
            return conflict(request,key)
        try:
            data = None
            if kind in ("notice", "issue", "file"):
                title = request.POST.get("title", "").strip()
                if not 1 <= len(title) <= 160:
                    raise ValueError("Enter a title of up to 160 characters.")
            if kind=="issue" and month and not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[012])",month):
                raise ValueError("Choose a valid issue month.")
            if structured is not None:
                if not structured.is_valid():
                    raise ValueError("Check the highlighted fields below.")
                clean=structured.cleaned_data
                if kind=="programme":
                    clean=sorted([e for e in clean if e and not e.pop("DELETE",False)],key=lambda e:e["date"])
                    if not clean:
                        raise ValueError("Include at least one event.")
                body=json.dumps(clean,default=str)
            elif kind == "notice":
                body = request.POST.get("body", "").strip()
                if not 1 <= len(body) <= 1200:
                    raise ValueError("Enter a notice of up to 1,200 characters.")
            elif kind == "page":
                values = {pos: request.POST.get(pos, original).strip() for pos, (_,original) in blocks.items()}
                if not values or any(len(v)>5000 for v in values.values()):
                    raise ValueError("Keep each section under 5,001 characters.")
                body = json.dumps({k:v for k,v in values.items() if v!=blocks[k][1]})
            else:
                data = pdf_bytes(request.FILES.get("pdf"))
            if kind=="page" and json.loads(body)==json.loads(old.body if old else "{}"):
                raise ValueError("Nothing changed. Edit a section before saving.")
            with transaction.atomic():
                if str(Revision.objects.filter(key=key).values_list("pk",flat=True).first() or 0)!=version:
                    return conflict(request,key)
                r = Revision.objects.create(key="issue:"+uuid4().hex if key=="issue" else key,
                                            title=title, body=body, pdf=data, issue_month=month, author=request.user.username)
            return redirect(review, pk=r.pk)
        except ValueError as exc:
            error = str(exc)
    fields = [(pos, tag, values.get(pos, text)) for pos,(tag,text) in blocks.items()]
    return render(request, "edit.html", dict(kind=kind, title=title, body=body,
                                            fields=fields, version=version, error=error, draft=draft, structured=structured, month=month))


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
                return conflict(request,item.key)
            if action == "discard" and not item.live:
                item.delete()
            elif action == "withdraw" and active == item:
                Revision.objects.create(key=item.key, title=item.title, withdrawn=True,
                                        live=True, author=request.user.username)
            elif action == "publish" and not item.withdrawn:
                if item.key in mismatches() and json.loads(item.body).keys()-page(name)[1].keys():
                    return conflict(request,item.key)
                if not item.live and item != check and not request.POST.get("confirm"):
                    return conflict(request,item.key)
                if not item.live:
                    item.delete()
                published = Revision.objects.create(key=item.key, title=item.title, body=item.body,
                                        pdf=item.pdf, issue_month=item.issue_month, live=True, author=item.author, publisher=request.user.username)
            else:
                return HttpResponse("Invalid action",status=400)
        if action=="publish":
            request.session["undo"] = published.pk
        messages.success(request, {"discard":"Draft discarded.", "withdraw":"Removed from the local site.",
                                  "publish":"Published to the local website."}[action])
        return redirect("/committee/")
    changed_template = item.key in mismatches() and item.body and json.loads(item.body).keys()-page(name)[1].keys()
    changes = []
    if kind == "page" and not item.withdrawn:
        new = json.loads(item.body)
        prior = json.loads(active.body) if active and active != item else {}
        for pos, (_, text) in page(name)[1].items():
            if new.get(pos,text) != prior.get(pos,text):
                changes.append((prior.get(pos,text), new.get(pos,text)))
    if kind=="details" and item.body:
        previous=json.loads(active.body) if active else {}
        changes=[(st.Details.base_fields[k].label + " · " + previous.get(k,""),v) for k,v in json.loads(item.body).items()]
    table=st.schedule(json.loads(item.body)) if kind=="programme" and item.body else ""
    return render(request, "review.html", dict(item=item, table=table, mismatch=changed_template, stale=not item.live and last!=item, active=item==active, changes=changes,
                  history=Revision.objects.filter(key=item.key).defer("pdf")[:30],
                  kind=kind, version=last.pk))


@login_required
def download(request, pk):
    item = get_object_or_404(Revision, pk=pk, pdf__isnull=False)
    response = HttpResponse(bytes(item.pdf),content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{slugify(item.title) or pk}.pdf"'
    return response

@login_required
@transaction.atomic
def undo(request):
    if request.method != "POST":
        return HttpResponseForbidden()
    r = get_object_or_404(Revision,pk=request.POST.get("published"),publisher=request.user.username,live=True)
    if latest(r.key) != r:
        return conflict(request,r.key)
    old = Revision.objects.filter(key=r.key,live=True,pk__lt=r.pk).first()
    Revision.objects.create(key=r.key,title=old.title if old else r.title,
        withdrawn=not old or old.withdrawn,body=old.body if old else "",
        pdf=old.pdf if old else None,issue_month=old.issue_month if old else "",
        author=old.author if old else request.user.username,publisher=request.user.username,live=True)
    messages.success(request,"Publication undone.")
    return redirect("/committee/")

@login_required
@require_GET
def preview(request, pk):
    """Render privately on the desk origin without executing any public scripts."""
    from .public import render as render_page, TemplateMismatch
    item = get_object_or_404(Revision,pk=pk,withdrawn=False)
    kind, _, name = item.key.partition(":")
    slug = {"details":"contact", "programme":st.PROGRAMME, "issue":"newsletter",
            "file":"2024qsc" if name.startswith("QCTA") else "membership-forms"}.get(kind,name)
    route = "/" if slug in ("","home") else f"/{slug}/"
    live = {item.key:item, **{k:v for k,v in current().items() if k!=item.key}}
    source = (settings.SITE / route.strip("/") / "index.html").read_text(encoding="utf8")
    try:
        html = render_page(source,route,live)
    except TemplateMismatch:
        return conflict(request,item.key)
    public = "http://127.0.0.1:4181"
    html = re.sub(r"<head[^>]*>",lambda m:m[0]+f'<base href="{public}/">',html,1)
    html = re.sub(r'(<a\b[^>]*?)\bhref=',r'\1data-disabled=',html,flags=re.I)
    response = HttpResponse(html)
    response["Content-Security-Policy"] = (
        f"sandbox; default-src 'none'; style-src 'unsafe-inline' {public}; "
        f"img-src {public} data:; font-src {public}; form-action 'none'; frame-ancestors 'none'")
    response["Referrer-Policy"] = "no-referrer"
    return response
