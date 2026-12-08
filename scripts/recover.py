"""Preserve the authorised public site and build a portable static copy.

Python standard library only. Original HTML/XML is kept under archive/original;
site/ contains the deployable copy. No login or private endpoints are requested.
"""
from __future__ import annotations
import concurrent.futures as futures
import hashlib
import html
from html.parser import HTMLParser
import json
import mimetypes
from pathlib import Path
import re
import time
from urllib.parse import urljoin, urlsplit, urlunsplit, unquote, parse_qs
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'
ARCHIVE = ROOT / 'archive'
BASE = 'https://www.goldcoastclaytargetclub.com/'
HOSTS = {'www.goldcoastclaytargetclub.com', 'goldcoastclaytargetclub.com'}
ASSET_EXT = {'.jpg','.jpeg','.png','.gif','.webp','.avif','.svg','.ico','.pdf','.doc','.docx','.rtf','.ppt','.pptx','.csv','.xls','.xlsx','.webm','.mp4','.mp3','.woff','.woff2','.ttf','.eot','.otf','.css','.js','.zip'}
CSS_URL = re.compile(r'url\(\s*[\"\']?([^\)\"\']+)[\"\']?\s*\)', re.I)
ABS_URL = re.compile(r'https?://(?:(?!&quot;|&#0?39;|&#x27;|&apos;)[^\s<>\"\'\\)])+')
CSS_IMPORT = re.compile(r'@import\s+[\"\']([^\"\']+)[\"\']',re.I)

def normal(url, base=BASE):
    url = html.unescape(url.strip())
    if not url or url.startswith(('data:', 'javascript:', 'mailto:', 'tel:', '#')):
        return None
    p = urlsplit(urljoin(base, url))
    if p.scheme not in ('http', 'https'):
        return None
    if p.hostname in HOSTS:
        q = p.query
        if Path(p.path).suffix.lower() in ASSET_EXT:
            q = ''  # WordPress cache versions don't identify distinct files.
        return urlunsplit(('https', 'www.goldcoastclaytargetclub.com', p.path or '/', q, ''))
    return urlunsplit((p.scheme, p.netloc, p.path, p.query, ''))

def internal(url):
    return urlsplit(url).hostname in HOSTS

def eligible(url):
    if not url or not internal(url):
        return False
    p = urlsplit(url)
    if any(x in p.path for x in ('wp-admin', 'wp-login', 'wp-json', 'xmlrpc.php', 'wp-comments-post.php', 'icwp-wpsf')):
        return False
    return not p.query or set(parse_qs(p.query,keep_blank_values=True)) <= {'page_id', 'p', 'attachment_id', 'paged'}

def local_path(url, ctype=''):
    p = urlsplit(url)
    path = unquote(p.path)
    parts = [re.sub(r'[<>:"|?*\x00-\x1f]', '_', x) for x in path.split('/') if x and x not in ('.','..')]
    is_html = 'text/html' in ctype or (not ctype and not Path(path).suffix)
    if not parts:
        parts = ['index.html']
    elif path.endswith('/') or (is_html and not Path(parts[-1]).suffix):
        parts.append('index.html')
    elif not Path(parts[-1]).suffix:
        parts[-1] += mimetypes.guess_extension(ctype.split(';')[0]) or '.bin'
    if not internal(url):
        parts = ['assets', 'external', p.hostname or 'unknown'] + parts
        if p.query:
            f = Path(parts[-1])
            parts[-1] = f.stem + '-' + hashlib.sha256(p.query.encode()).hexdigest()[:12] + (f.suffix or ('.css' if 'css' in ctype else '.bin'))
    elif p.query:
        f = Path(parts[-1])
        parts[-1] = f.stem + '-' + hashlib.sha256(p.query.encode()).hexdigest()[:12] + (f.suffix or '.html')
    return Path(*parts)

class Discovery(HTMLParser):
    def __init__(self, base):
        super().__init__(convert_charrefs=True)
        self.base, self.links, self.assets, self.forms, self.external = base, set(), set(), [], set()
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'form':
            self.forms.append({'action': urljoin(self.base, a.get('action') or self.base), 'method': a.get('method','get')})
        if tag == 'a' and a.get('href') and a['href'] != 'a':
            u = normal(a['href'], self.base)
            if u and eligible(u): self.links.add(u)
            elif u: self.external.add(u)
        for name in ('src', 'poster', 'data-src', 'data-original', 'data-lazy-src', 'data-lazyload'):
            if a.get(name) and tag != 'iframe':
                u = normal(a[name], self.base)
                if u: self.assets.add(u)
        if tag == 'object' and a.get('data'):
            u=normal(a['data'],self.base)
            if u:self.assets.add(u)
        for name in ('srcset', 'data-srcset', 'data-lazy-srcset'):
            for entry in (a.get(name) or '').split(','):
                if entry.strip():
                    u = normal(entry.strip().split()[0], self.base)
                    if u:self.assets.add(u)
        if tag == 'link' and any(x in (a.get('rel') or '') for x in ('stylesheet', 'icon', 'preload')) and a.get('href'):
            u=normal(a['href'],self.base)
            if u:self.assets.add(u)
        if tag=='meta' and a.get('content') and a.get('property','').startswith('og:image'):
            u=normal(a['content'],self.base)
            if u:self.assets.add(u)
        if tag=='iframe' and a.get('src'):self.external.add(urljoin(self.base,a['src']))

def fetch(url):
    for attempt in range(3):
        try:
            req = Request(url, headers={'User-Agent':'GCCTC-Authorised-Preservation/1.0','Accept-Encoding':'identity'})
            with urlopen(req, timeout=45) as r:
                data=r.read()
                return {'url':url,'final_url':normal(r.url) or r.url,'status':r.status,'content_type':r.headers.get('Content-Type',''),'data':data}
        except HTTPError as e:
            return {'url':url,'status':e.code,'error':str(e)}
        except Exception as e:
            if attempt==2:return {'url':url,'status':0,'error':str(e)}
            time.sleep(1+attempt)

def write_json(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')

def main():
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('--refresh',action='store_true',help='Fetch again rather than reuse recorded original bytes')
    ap.add_argument('--assets-only',action='store_true',help='Preserve linked public static files without requesting uncached WordPress pages')
    ap.add_argument('--retry-failed',action='store_true',help='Retry previously recorded unavailable URLs')
    args=ap.parse_args()
    SITE.mkdir(parents=True,exist_ok=True)
    ARCHIVE.mkdir(parents=True,exist_ok=True)
    previous = json.loads((ARCHIVE/'inventory.json').read_text(encoding='utf-8')) if (ARCHIVE/'inventory.json').exists() else []
    cache={r['url']:r for r in previous if r.get('status')==200}
    pending={BASE,BASE+'wp-sitemap.xml',BASE+'robots.txt'}
    pending.update(cache)
    seen=set() if args.retry_failed else {r['url'] for r in previous if r.get('status')!=200}
    records=[]; mapping={}; text_files={}; forms=[]; external=set()
    while pending:
        candidates=pending-seen
        if args.assets_only:
            candidates={u for u in candidates if u in cache or Path(urlsplit(u).path).suffix.lower() in ASSET_EXT or urlsplit(u).hostname=='fonts.googleapis.com'}
        batch=sorted(candidates)[:(4 if args.assets_only else 1)]
        pending.difference_update(batch)
        if not batch:break
        seen.update(batch)
        downloads=[]
        with futures.ThreadPoolExecutor(max_workers=2 if args.assets_only else 1) as pool:
            jobs={}
            for u in batch:
                cached=cache.get(u)
                if cached and not args.refresh:
                    src=ROOT/cached['original_path']
                    if src.exists():
                        cached_data=src.read_bytes()
                        if hashlib.sha256(cached_data).hexdigest()!=cached['sha256']:
                            raise RuntimeError('Cached original hash mismatch: '+cached['original_path'])
                        downloads.append({**cached,'data':cached_data});continue
                jobs[pool.submit(fetch,u)]=u
            for f in futures.as_completed(jobs):downloads.append(f.result())
        for r in downloads:
            u=r['url']; data=r.pop('data',None)
            if data is None:
                if r.get('status')==503 and not args.assets_only:
                    records.append(r)
                    write_json(ARCHIVE/'inventory.json',records + [x for x in previous if x['url'] not in {y['url'] for y in records}])
                    raise RuntimeError('Origin returned HTTP 503 at '+u+'; stopping page requests to respect rate limits.')
                records.append(r);print(f"FAILED {r['status']} {u}",flush=True);continue
            ct=r.get('content_type',''); final=r['final_url']; path=local_path(final,ct)
            if 'text/html' in ct:
                pattern=rb'AIza[0-9A-Za-z_-]{35}'
                if re.search(pattern,data):
                    private=ROOT/'.git'/'preservation-private'/path
                    private.parent.mkdir(parents=True,exist_ok=True);private.write_bytes(data)
                    r['source_response_sha256']=hashlib.sha256(data).hexdigest()
                    r['source_response_bytes']=len(data)
                    r['redactions']=['Old Google Maps browser key omitted from public repository; raw response retained in local Git metadata.']
                    data=re.sub(pattern,b'',data)
            r.update(path=path.as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
            istext = any(x in ct for x in ('text/html','text/css','javascript','xml','text/plain'))
            orig=Path('archive/original')/path if istext else Path('site')/path
            r['original_path']=orig.as_posix()
            target=ROOT/orig;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
            # Use directory URLs for pages so relative links keep their original meaning.
            mapped='/' + path.as_posix()
            if mapped.endswith('/index.html'):mapped=mapped[:-10]
            if mapped=='/index.html':mapped='/'
            mapping[u]=mapped;mapping[final]=mapped
            if istext:text_files[path.as_posix()]=(data.decode('utf-8',errors='replace'),final,ct)
            if 'text/html' in ct:
                parser=Discovery(final)
                try:parser.feed(data.decode('utf-8',errors='replace'))
                except Exception as e:r['parse_warning']=str(e)
                pending.update(parser.links)
                pending.update(parser.assets)
                forms.extend({'page':final,**f} for f in parser.forms)
                external.update(parser.external)
            if 'xml' in ct and 'sitemap' in urlsplit(final).path:
                try:
                    for e in ET.fromstring(data).iter():
                        if e.tag.endswith('loc') and e.text:
                            link=normal(e.text,final)
                            if eligible(link):pending.add(link)
                except ET.ParseError:r['parse_warning']='Invalid XML sitemap'
            if istext:
                txt=data.decode('utf-8',errors='replace')
                for value in (CSS_URL.findall(txt) if ('css' in ct or 'html' in ct) else []):
                    value=value.strip()
                    link=normal(value,final)
                    if link and (Path(urlsplit(link).path).suffix.lower() in ASSET_EXT or urlsplit(link).hostname=='fonts.googleapis.com'):pending.add(link)
                if 'css' in ct:
                    pending.update(u for v in CSS_IMPORT.findall(txt) if (u:=normal(v,final)))
                for link in ABS_URL.findall(html.unescape(txt)):
                    link=normal(link.rstrip(';,'),final)
                    if link and ((internal(link) and Path(urlsplit(link).path).suffix.lower() in ASSET_EXT) or urlsplit(link).hostname=='fonts.googleapis.com'):
                        pending.add(link)
            records.append(r)
        write_json(ARCHIVE/'inventory.json',records + [x for x in previous if x['url'] not in {y['url'] for y in records}])
        print(f'Preserved {sum(r.get("status")==200 for r in records)} files; queued {len(pending-seen)}',flush=True)
        if len(seen)>2500:raise RuntimeError('Crawl exceeded safety bound; inspect before continuing')
        if jobs:time.sleep(2 if args.assets_only else 5)
    records += [x for x in previous if x['url'] not in {y['url'] for y in records}]
    write_json(ARCHIVE/'inventory.json',records)
    write_json(ARCHIVE/'url-map.json',mapping)
    write_json(ARCHIVE/'forms.json',forms)
    write_json(ARCHIVE/'external-links.json',sorted(external))
    write_json(ARCHIVE/'failures.json',[r for r in records if r.get('status')!=200])
    summary={'captured_at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'source':BASE,'successful_files':sum(r.get('status')==200 for r in records),'html_pages':sum('text/html' in r.get('content_type','') for r in records if r.get('status')==200),'pdf_files':sum(r.get('path','').lower().endswith('.pdf') for r in records if r.get('status')==200),'bytes':sum(r.get('bytes',0) for r in records),'failed_urls':sum(r.get('status')!=200 for r in records),'forms':len(forms)}
    write_json(ARCHIVE/'summary.json',summary)
    summary['capture_mode']='linked-assets' if args.assets_only else 'public-crawl'
    summary['archived_fallbacks']=sum(r.get('provenance')=='internet_archive' for r in records)
    write_json(ARCHIVE/'summary.json',summary)
    print(json.dumps(summary,indent=2),flush=True)
    from prepare import main as build_site
    build_site()

if __name__=='__main__':main()
