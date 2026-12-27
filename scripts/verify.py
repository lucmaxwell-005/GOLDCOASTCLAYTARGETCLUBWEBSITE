"""Check captured bytes, essential routes and local asset/link resolution."""
import hashlib
import json
from pathlib import Path
from urllib.parse import urljoin,urlsplit,unquote
import re
from html.parser import HTMLParser
from recover import ROOT,SITE,ARCHIVE,BASE,Discovery,CSS_URL,ASSET_EXT,internal,normal

class Origins(HTMLParser):
    def __init__(self):super().__init__();self.remaining=[];self.map_styles=[]
    def handle_starttag(self,tag,attrs):
        attributes = dict(attrs)
        if 'gcctc-preserved-map' in (attributes.get('class') or '').split():
            declarations = (attributes.get('style') or '').split(';')
            self.map_styles.append({k.strip(): v.strip() for k, _, v in
                                    (d.partition(':') for d in declarations)})
        for k,v in attrs:
            if k in ('href','src','srcset','data-src','data-srcset') and v:
                for u in re.findall(r'https?://[^\s,]+',v):
                    if internal(u) or urlsplit(u).hostname in ('fonts.googleapis.com','fonts.gstatic.com'):
                        self.remaining.append(u)

EMBEDDED=re.compile(r'["\'](\\?/(?:wp-content|wp-includes|assets)(?:\\?/[^"\'\\\s<>?#]+)+\.(?:'+'|'.join(e.lstrip('.') for e in sorted(ASSET_EXT))+r'))["\'?#]',re.I)

REQUIRED=['/','/about-us/','/coaching/','/contact/','/history/','/membership-forms/','/membersonlypractice/','/new-shooters/','/newsletter/','/practicevisitors/','/2023-corporate/','/shooting-programmes/','/2024qsc/','/club-shooting-programme/','/volunteers/']

NODE_SYNTAX = r"""
const vm = require('vm'); let input = '';
process.stdin.on('data', d => input += d).on('end', () => {
  const bad = [];
  for (const [name, code, module] of JSON.parse(input)) {
    try { module ? new vm.SourceTextModule(code) : new vm.Script(code); }
    catch (e) { if (!(module && e instanceof TypeError)) bad.push(name + ': ' + e.message); }
  }
  process.stdout.write(JSON.stringify(bad));
});
"""

def javascript_errors():
    """Syntax-check built JavaScript with Node when installed (optional tool)."""
    import shutil,subprocess
    node=shutil.which('node')
    if not node:return None
    items=[]
    for path in SITE.rglob('*.js'):
        items.append(['/'+path.relative_to(SITE).as_posix(),path.read_text(encoding='utf-8',errors='replace'),False])
    for path in SITE.rglob('*.html'):
        text=path.read_text(encoding='utf-8',errors='replace')
        for i,(attrs,body) in enumerate(re.findall(r'<script\b([^>]*)>(.*?)</script>',text,re.S|re.I)):
            if 'src=' in attrs or not body.strip():continue
            kind=re.search(r'type=[\"\']([^\"\']+)',attrs)
            kind=kind.group(1).lower() if kind else 'text/javascript'
            if kind not in ('text/javascript','application/javascript','module'):continue
            items.append([f'/{path.relative_to(SITE).as_posix()} inline script {i+1}',body,kind=='module'])
    result=subprocess.run([node,'--experimental-vm-modules','-e',NODE_SYNTAX],input=json.dumps(items),capture_output=True,text=True,encoding='utf-8')
    if result.returncode:return ['Node syntax check failed to run: '+result.stderr.strip()[:300]]
    return json.loads(result.stdout or '[]')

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
        if route == '/contact/':
            checks += 1
            expected = {'width':'50%', 'margin-left':'25%', 'height':'250px', 'box-sizing':'border-box'}
            if len(origins.map_styles) != 1 or not expected.items() <= origins.map_styles[0].items():
                errors.append('Contact map fallback must retain the centred half-width, 250px archived layout')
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
    # Local asset paths inside scripts and JSON (often written as \/wp-content\/...).
    unavailable={r['url'] for r in records if r.get('status')!=200}
    for path in list(SITE.rglob('*.html'))+list(SITE.rglob('*.js'))+list(SITE.rglob('*.json')):
        route='/'+path.relative_to(SITE).as_posix()
        text=re.sub(r'sourceURL=\S+','',path.read_text(encoding='utf-8',errors='replace'))
        for value in EMBEDDED.findall(text):
            u=normal(value.replace('\\/','/'),BASE)
            if not u:continue
            checks+=1
            if not exists(u):errors.append(f'{route}: missing script-embedded asset {urlsplit(u).path}')
    # A rebuild must not escape already escaped URLs again (https:\/\/ -> https:\\/\\/).
    for r in records:
        if r.get('status')!=200 or not r['original_path'].startswith('archive/original/'):continue
        built=SITE/r['path']
        if not built.exists():continue
        checks+=1
        original=(ROOT/r['original_path']).read_bytes().count(b'\\\\/')
        if built.read_bytes().count(b'\\\\/')>original:errors.append(f'/{r["path"]}: URL escaping doubled during build')
    # URL rewriting must never alter JavaScript code, e.g. createObjectURL(x) -> createObjecturl("/x").
    calls=re.compile(rb'[A-Za-z_$][\w$]*\(')
    from collections import Counter
    for r in records:
        if r.get('status')!=200 or 'javascript' not in r.get('content_type','') or not r['original_path'].startswith('archive/original/'):continue
        built=SITE/r['path']
        if not built.exists():continue
        checks+=1
        if Counter(calls.findall((ROOT/r['original_path']).read_bytes()))!=Counter(calls.findall(built.read_bytes())):
            errors.append(f'/{r["path"]}: JavaScript calls changed during build')
    # Sitemap and robots targets: undocumented gaps are errors, documented ones warnings.
    for name in ('wp-sitemap.xml','robots.txt'):
        path=SITE/name
        if not path.exists():continue
        text=path.read_text(encoding='utf-8',errors='replace')
        targets=re.findall(r'<loc>([^<]+)</loc>',text)+re.findall(r'^Sitemap:\s*(\S+)',text,re.M)+re.findall(r'<\?xml-stylesheet[^>]*href="([^"]+)"',text)
        for value in targets:
            u=normal(value,BASE)
            if not u or not internal(u):continue
            checks+=1
            if exists(u):continue
            if u in unavailable:warnings.append(f'/{name}: references documented unavailable {urlsplit(u).path}')
            else:errors.append(f'/{name}: references missing {urlsplit(u).path}')
    js=javascript_errors();checks+=1
    if js is None:warnings.append('JavaScript syntax not checked: Node is not installed')
    else:errors.extend('JavaScript syntax error: '+e for e in js)
    pdfs=list(SITE.rglob('*.pdf'))
    checks+=1
    if not pdfs:errors.append('No newsletter/form PDF documents captured')
    for path in pdfs:
        checks+=1
        with path.open('rb') as f:
            if f.read(5)!=b'%PDF-':errors.append('Not a valid PDF signature: /'+path.relative_to(SITE).as_posix())
    report={'passed':not errors,'checks':checks,'html_files':len(list(SITE.rglob('*.html'))),'pdf_files':len(pdfs),'errors':sorted(set(errors)),'warnings':sorted(set(warnings))}
    # Verification prints evidence; it leaves the reviewed repository unchanged.
    print(json.dumps(report,indent=2))
    return 0 if report['passed'] else 1

if __name__=='__main__':raise SystemExit(main())
