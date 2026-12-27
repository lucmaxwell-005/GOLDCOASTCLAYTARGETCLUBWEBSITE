"""Committee forms for shared information and the annual programme."""
from datetime import date
import json
import re
from html import escape, unescape
from urllib.parse import quote
from django import forms
from django.conf import settings
from django.forms import formset_factory

PROGRAMME = "club-shooting-programme"
NAMES = {"details":"Club details & hours", "programme":"Shooting programme"}
FILES = {
    "GCCTC-MembershipNewMember2026.pdf":"New membership form",
    "GCCTC_MembershipRenewal2026.pdf":"Membership renewal form",
    "GCCTCQSCAaffilaitedmembership2024.pdf":"Affiliated membership form",
    "QCTAPROGRAMBOOKDETAILS-2024.pdf":"QCTA programme booklet",
}


class Details(forms.Form):
    contact = forms.CharField(label="Public contact or role", max_length=100)
    phone = forms.RegexField(r"^[+0-9 ()-]{6,30}$", label="Public phone")
    landline = forms.RegexField(r"^[+0-9 ()-]{6,30}$", label="Club landline", required=False)
    email = forms.EmailField(label="Club email")
    address = forms.CharField(label="Street address for directions",max_length=180)
    captains = forms.CharField(widget=forms.Textarea(attrs={"rows":5}),label="Discipline captains · one per line")
    visitors = forms.CharField(required=False,label="Visitor hours · leave blank to retain existing text")
    members = forms.CharField(required=False,label="Member hours · leave blank to retain existing text")


def defaults():
    source = (settings.SITE/"contact/index.html").read_text(encoding="utf8")
    # Public contact as printed on the recovered BradPark-300x112 image.
    return dict(landline="(07) 5546 1368",contact="Brad Park",phone="0432 040 927",email=re.search('mailto:([^"]+)',source)[1],
                address=source.split("Address</strong><br />")[1].split("</p>")[0].strip(),
                captains="\n".join(re.findall("<p>(.*?)</p>",source.split("Discipline Captains</h3>")[1].split("</section>")[0])))


class Event(forms.Form):
    date = forms.DateField(widget=forms.DateInput(format="%Y-%m-%d", attrs={"type":"date"}))
    time = forms.CharField(max_length=50,required=False)
    title = forms.CharField(max_length=240)
    details = forms.CharField(max_length=400,required=False)
    cancelled = forms.BooleanField(required=False)


Events = formset_factory(Event, extra=0, can_delete=True, max_num=300, validate_max=True)


def original_events(source):
    result = []
    year = 2023
    for row in re.findall(r"<tr.*?</tr>",source,re.S):
        cells = [unescape(re.sub("<.*?>","",c)).strip() for c in re.findall("<td.*?>(.*?)</td>",row,re.S)]
        if len(cells)!=4 or cells[0]=="Month":
            continue
        if cells[0]:
            import calendar
            month = list(calendar.month_name).index(cells[0])
            if month==1:
                year=2024
        day = int(re.search(r"\d+",cells[1])[0])
        result.append(dict(date=date(year,month,day).isoformat(),time=cells[2],title=cells[3]))
    return result


def schedule(events):
    rows = []
    for e in events:
        day = date.fromisoformat(e["date"]).strftime("%a %d %b %Y")
        status = "<strong>Cancelled · </strong>" if e.get("cancelled") else ""
        rows.append(f'<tr><td>{day}</td><td>{escape(e["time"])}</td><td>{status}{escape(e["title"])}<br>{escape(e.get("details",""))}</td></tr>')
    return ('<h2>Club shooting programme</h2><table class="program"><thead><tr><th>Date</th>'
            '<th>Time</th><th>Event</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>")


def shared(source,route,live):
    if route=="/club-shooting-programme/" and "programme" in live:
        table=schedule(json.loads(live["programme"].body))
        source=re.sub(r'<h2>.*?</table>(?=.*?entry-footer).*?(?=</div><footer class="entry-footer")',
                      lambda _:table,source,1,flags=re.S)
    if "details" not in live:
        if "BradPark-300x112.jpg" not in source:
            return source
        d=defaults()
    else:
        d=json.loads(live["details"].body)
    text={k:escape(v) for k,v in d.items()}
    email=f'<a href="mailto:{text["email"]}">{text["email"]}</a>'
    phone=f'<a href="tel:{re.sub("[^+0-9]","",d["phone"])}">{text["phone"]}</a>'
    card=f'<strong>{text["contact"]}</strong><br>{phone}<br>{email}'
    source=re.sub(r'<img[^>]*BradPark-300x112.jpg[^>]*>',lambda _:card,source)
    source=re.sub(r'<a href="mailto:[^"]+"[^>]*>Click here to Email Us</a>',lambda _:email,source)
    if "details" not in live:
        return source
    source=re.sub(r'(<strong>Address</strong><br />).*?</p>',lambda m:m[1]+text["address"]+'</p>',source,1,flags=re.S)
    source=re.sub(r'api=1&amp;query=[^"]+',lambda _:'api=1&amp;query='+quote(d["address"]),source)
    source=re.sub(r'(Discipline Captains</h3>\s*<div class="textwidget">).*?</div>',
                  lambda m:m[1]+''.join('<p>'+escape(line)+'</p>' for line in d['captains'].splitlines())+'</div>',source,flags=re.S)
    source=source.replace("Club Phone Number (07) 5546 1368","Club Phone Number "+(text.get("landline") or text["phone"]))
    if d["visitors"]:
        source=re.sub(r'Saturday Practice 1\.00 p\.m\. to 4\.00 p\.m\. ',lambda _:text["visitors"]+" ",source)
        source=source.replace('These are held on most Saturdays between 1.00 pm and 4.00 pm.',text["visitors"])
        source=source.replace("Come and Try shoots from 1.00 p.m.","Come and Try shoots")
    if d["members"] and route=="/membersonlypractice/":
        source=re.sub(r'<p><strong><u>Thursday .*?</p>\s*<p><strong><u>Friday .*?</p>',
                      lambda _:'<p>'+text['members']+'</p>',source,1,flags=re.S)
    if route=="/contact/":
        hours="".join(f'<p><strong>{k.title()}</strong> · {text[k]}</p>' for k in ("visitors","members") if d[k])
        source=source.replace('</main>',hours+'</main>',1)
    return source
