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
    return dict(landline="(07) 5546 1368",contact="Brad Park",phone="0432 040 927",email="secretary@goldcoastclaytargetclub.com",
                address=source.split("Address</strong><br />")[1].split("</p>")[0].strip(),
                captains="\n".join(re.findall("<p>(.*?)</p>",source.split("Discipline Captains</h3>")[1].split("</section>")[0])))


class Event(forms.Form):
    date = forms.DateField(widget=forms.DateInput(format="%Y-%m-%d", attrs={"type":"date"}))
    time = forms.CharField(max_length=50,required=False)
    title = forms.CharField(max_length=240)
    details = forms.CharField(max_length=400,required=False)
    copied = forms.BooleanField(required=False,widget=forms.HiddenInput)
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


def schedule(events, review=False):
    rows = []
    for e in events:
        day = date.fromisoformat(e["date"]).strftime("%a %d %b %Y")
        status = "<strong>Cancelled · </strong>" if e.get("cancelled") else ""
        if review and e.get("copied"):
            status="Check date · "+status
        rows.append(f'<tr><td>{day}</td><td>{escape(e["time"])}</td><td>{status}{escape(e["title"])}<br>{escape(e.get("details",""))}</td></tr>')
    return ('<h2>Club shooting programme</h2><table class="program"><thead><tr><th>Date</th>'
            '<th>Time</th><th>Event</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>")


def managed(slug, value):
    rules = {
        "practicevisitors": ("Saturday Practice 1.", "Olympic Trap 10.", "Club Phone Number", "Come and Try shoots from"),
        "membersonlypractice": ("Thursday 10.", "Friday 10.", "appropriately licenced"),
        "contact": ("Address", "Gross Rd"),
        "2023-corporate": ("CONTACT BRAD",),
        "about-us": ("Practice is available most Saturdays",),
        "new-shooters": ("These are held on most Saturdays",),
    }
    return any(part in value for part in rules.get(slug, ()))


def shared(source,route,live):
    if route=="/club-shooting-programme/" and "programme" not in live:
        # Retain the recorded date. The later September 14 was a Saturday.
        source=re.sub(r"(>April</td>.*?)Saturday 14<sup>th</sup>",
                      lambda m:m[1]+"Sunday 14<sup>th</sup>",source,1,flags=re.S)
    if route=="/club-shooting-programme/" and "programme" in live:
        table=schedule(json.loads(live["programme"].body))
        source=re.sub(r'<h2>.*?</table>(?=.*?entry-footer).*?(?=</div><footer class="entry-footer")',
                      lambda _:table,source,1,flags=re.S)
    if "details" not in live:
        if "BradPark-300x112.jpg" not in source:
            return source
        d=dict(defaults(),visitors="",members="")
    else:
        d=json.loads(live["details"].body)
    text={k:escape(v) for k,v in d.items()}
    email=f'<a href="mailto:{text["email"]}">{text["email"]}</a>'
    phone=f'<a href="tel:{re.sub("[^+0-9]","",d["phone"])}">{text["phone"]}</a>'
    card=f'<strong>{text["contact"]}</strong><br>{phone}<br>{email}'
    source=re.sub(r'<img[^>]*BradPark-300x112.jpg[^>]*>',lambda _:card,source)
    source=re.sub(r'<p><a href="mailto:[^"]+"[^>]*>Click here to Email Us</a></p>', "",source)
    source=source.replace("CONTACT BRAD FOR MORE INFORMATION","Contact us for more information")
    if route=="/contact/":
        hours="".join(f'<p><strong>{k.title()}</strong> · {text[k]}</p>' for k in ("visitors","members") if d[k])
        if text.get("landline"):
            hours+=f'<p>Club phone · {text["landline"]}</p>'
        source=re.sub(r'(<strong>Address</strong><br />.*?</p>)',lambda m:m[1]+hours,source,1,flags=re.S)
    if "details" not in live:
        return source
    source=source.replace("please contact Paul Santarossa at the club number","please call the club")
    source=re.sub(r'(<strong>Address</strong><br />).*?</p>',lambda m:m[1]+text["address"]+'</p>',source,1,flags=re.S)
    source=re.sub(r'api=1&amp;query=[^"]+',lambda _:'api=1&amp;query='+quote(d["address"]),source)
    source=re.sub(r'(Discipline Captains</h3>\s*<div class="textwidget">).*?</div>',
                  lambda m:m[1]+''.join('<p>'+escape(line)+'</p>' for line in d['captains'].splitlines())+'</div>',source,flags=re.S)
    source=source.replace("Club Phone Number (07) 5546 1368","Club Phone Number "+(text.get("landline") or text["phone"]))
    if d["visitors"]:
        source=re.sub(r'Saturday Practice 1\.00 p\.m\. to 4\.00 p\.m\. ',lambda _:text["visitors"]+" ",source)
        sentence = text["visitors"].rstrip(".") + ". "
        for phrase in ("These are held on most Saturdays between 1.00 pm and 4.00 pm.",
                       "Practice is available most Saturdays from 1.00 p.m. to 4.00 p.m."):
            source=source.replace(phrase,sentence)
        source=source.replace("Come and Try shoots from 1.00 p.m.","Come and Try shoots")
    if d["members"] and route=="/membersonlypractice/":
        source=re.sub(r"<u>Thursday [^<]*</u>",lambda _:"<u>"+text["members"]+"</u>",source,1)
        source=re.sub(r"<u>Friday [^<]*</u>", "<u>Practice conditions</u> ",source,1)
    return source


def event_changes(before, after):
    def describe(event):
        values = [event.get(k) or "" for k in ("date","time","title","details")]
        if event.get("cancelled"):
            values.append("Cancelled")
        return " · ".join(v.replace("\n","") for v in values if v)
    remaining = list(after)
    missing = []
    for event in before:
        match = next((e for e in remaining if describe(e)==describe(event)),None)
        if match:
            remaining.remove(match)
        else:
            missing.append(event)
    changes=[]
    for event in missing:
        match=next((e for e in remaining if (e["date"],e["time"])==(event["date"],event["time"])),None)
        if match:
            changes.append("Changed: "+describe(event)+" → "+describe(match))
            remaining.remove(match)
        else:
            changes.append("Removed: "+describe(event))
    return changes+["Added: "+describe(e) for e in remaining]
