"""Check captured bytes, essential routes and local asset/link resolution."""
import hashlib
import json
from pathlib import Path
from urllib.parse import urljoin,urlsplit,unquote
import re
from html.parser import HTMLParser
from recover import ROOT,SITE,ARCHIVE,BASE,Discovery,CSS_URL,ASSET_EXT,internal,normal

class Origins(HTMLParser):
    def __init__(self):super().__init__();self.remaining=[]
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('href','src','srcset','data-src','data-srcset') and v:
                for u in re.findall(r'https?://[^\s,]+',v):
                    if internal(u) or urlsplit(u).hostname in ('fonts.googleapis.com','fonts.gstatic.com'):
                        self.remaining.append(u)

REQUIRED=['/','/about-us/','/coaching/','/contact/','/history/','/membership-forms/','/membersonlypractice/','/new-shooters/','/newsletter/','/practicevisitors/','/2023-corporate/','/shooting-programmes/','/2024qsc/','/club-shooting-programme/','/volunteers/']

def exists(url):
    p=urlsplit(url);path=SITE/unquote(p.path).lstrip('/')
    return path.is_file() or (path/'index.html').is_file()

def main():
    records=json.loads((ARCHIVE/'inventory.json').read_text(encoding='utf-8'))
    errors=[];warnings=[];checks=0
    for r in records:
        if r.get('status')!=200:continue
        path=ROOT/r['original_path'];checks+=1
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest()!=r['sha256']:
            errors.append('Original hash mismatch or missing: '+r['original_path'])
    for route in REQUIRED:
        checks+=1
        if not exists(route):errors.append('Essential route missing: '+route)
    for path in SITE.rglob('*.html'):
        route='/'+path.relative_to(SITE).as_posix()
        if route.endswith('index.html'):route=route[:-10]
        text=path.read_text(encoding='utf-8');p=Discovery(urljoin(BASE,route));p.feed(text)
        origins=Origins();origins.feed(text)
        errors.extend(f'{route}: origin-dependent asset or link {u}' for u in origins.remaining)
        for u in p.assets | p.links:
            if internal(u):
                if urlsplit(u).query:
                    warnings.append('Legacy query link: '+u);continue
                checks+=1
                if not exists(u):errors.append(f'{route}: missing local reference {urlsplit(u).path}')
        for value in CSS_URL.findall(text):
            u=normal(value,urljoin(BASE,route))
            if u and internal(u) and Path(urlsplit(u).path).suffix.lower() in ASSET_EXT:
                checks+=1
                if not exists(u):errors.append(f'{route}: missing inline CSS asset {urlsplit(u).path}')
        for u in re.findall(r'https?://(?:www\.)?goldcoastclaytargetclub\.com/[^\s\"\'<>]*',text):
            if any(x in u for x in ('wp-admin/','wp-json/','xmlrpc.php')):
                warnings.append(f'{route}: original server metadata/configuration remains: {u[:150]}')
    for path in SITE.rglob('*.css'):
        route='/'+path.relative_to(SITE).as_posix()
        for value in CSS_URL.findall(path.read_text(encoding='utf-8',errors='replace')):
            u=normal(value,urljoin(BASE,route))
            if u and internal(u):
                checks+=1
                if not exists(u):errors.append(f'{route}: missing CSS asset {urlsplit(u).path}')
    pdfs=list(SITE.rglob('*.pdf'))
    checks+=1
    if not pdfs:errors.append('No newsletter/form PDF documents captured')
    report={'passed':not errors,'checks':checks,'html_files':len(list(SITE.rglob('*.html'))),'pdf_files':len(pdfs),'errors':sorted(set(errors)),'warnings':sorted(set(warnings))}
    # Verification prints evidence; it leaves the reviewed repository unchanged.
    print(json.dumps(report,indent=2))
    return 0 if report['passed'] else 1

if __name__=='__main__':raise SystemExit(main())
