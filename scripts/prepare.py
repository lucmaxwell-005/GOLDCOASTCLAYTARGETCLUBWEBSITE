"""Rebuild the portable website from original responses; no network needed."""
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit,quote,urljoin
from recover import ROOT, SITE, ARCHIVE, ASSET_EXT, normal, internal, CSS_URL, CSS_IMPORT, ABS_URL, Discovery

ESCAPED_URL=re.compile(r'https?:\\/\\/(?:(?!&quot;|&#0?39;|&#x27;|&apos;)[^\s<>\"\')])+')

def rewrite_urls(text,base,mapping,css_rules=True):
    def resolve(value):
        decoded=html.unescape(value.replace('\\/','/'))
        for candidate,tail in ((decoded,''),(decoded.rstrip(';,'),decoded[len(decoded.rstrip(';,')):])):
            key=normal(candidate,base)
            if key in mapping:
                fragment=urlsplit(candidate).fragment
                return mapping[key]+('#'+fragment if fragment else '')+tail
        key=normal(decoded,base)
        if key and internal(key):
            p=urlsplit(decoded if decoded.startswith(('http:','https:')) else urljoin(base,decoded))
            return p.path+('?'+p.query if p.query else '')+('#'+p.fragment if p.fragment else '')
        return None
    # Leave unmatched URLs byte-for-byte: re-escaping an already escaped URL
    # doubles its backslashes, and adding CSS quotes breaks CSS held in JS strings.
    def escaped(m):
        local=resolve(m.group(0))
        return local.replace('/','\\/') if local else m.group(0)
    def css(m):
        value=m.group(1).strip()
        # url() also matches JavaScript such as createObjectURL(this.response);
        # only path-like values are CSS references.
        if not (value.startswith(('/','./','../','http:','https:')) or Path(urlsplit(value).path).suffix.lower() in ASSET_EXT):
            return m.group(0)
        local=resolve(value)
        return m.group(0).replace(value,local,1) if local else m.group(0)
    def css_import(m):
        local=resolve(m.group(1))
        return m.group(0).replace(m.group(1),local,1) if local else m.group(0)
    text=ESCAPED_URL.sub(escaped,text)
    text=ABS_URL.sub(lambda m:resolve(m.group(0)) or m.group(0),text)
    if css_rules:
        text=CSS_URL.sub(css,text)
        text=CSS_IMPORT.sub(css_import,text)
    # Relative legacy query links need the same verified map as absolute URLs.
    attr=re.compile(r'((?:href|src|action)\s*=\s*)([\"\'])([^\"\']+)(\2)',re.I)
    text=attr.sub(lambda m:m[1]+m[2]+(resolve(m[3]) or m[3])+m[4],text)
    return text

class Text(HTMLParser):
    def __init__(self):
        super().__init__();self.text=[];self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'):self.skip+=1
    def handle_endtag(self,tag):
        if tag in ('script','style'):self.skip=max(0,self.skip-1)
    def handle_data(self,data):
        if not self.skip:self.text.append(data)

def clean_text(markup):
    p=Text();p.feed(markup)
    return re.sub(r'\s+',' ',' '.join(p.text)).strip()

def main():
    records=json.loads((ARCHIVE/'inventory.json').read_text(encoding='utf-8'))
    mapping={}; pages=[]; forms=[]; external=set()
    good=[r for r in records if r.get('status')==200 and (ROOT/r['original_path']).exists()]
    for r in good:
        path='/'+r['path']
        if path.endswith('/index.html'):path=path[:-10]
        if path=='/index.html':path='/'
        mapping[r['url']]=quote(path,safe='/');mapping[r['final_url']]=quote(path,safe='/')
    for r in good:
        ct=r['content_type'];target=SITE/r['path'];target.parent.mkdir(parents=True,exist_ok=True)
        if not any(x in ct for x in ('text/html','text/css','javascript','xml','text/plain')):
            if (ROOT/r['original_path']).resolve()!=target.resolve():shutil.copyfile(ROOT/r['original_path'],target)
            continue
        txt=(ROOT/r['original_path']).read_text(encoding='utf-8',errors='replace')
        # The old host's Maps configuration is not a credential for the new host.
        txt=re.sub(r'AIza[0-9A-Za-z_-]{35}','',txt)
        base=r['final_url']
        txt=rewrite_urls(txt,base,mapping,css_rules='javascript' not in ct)
        if 'text/html' in ct:
            parser=Discovery(base);parser.feed((ROOT/r['original_path']).read_text(encoding='utf-8',errors='replace'))
            forms.extend({'page':base,**f} for f in parser.forms);external.update(parser.external)
            # Server-side anti-bot tokens and traps have no role in a static copy.
            txt=re.sub(r'<script\b[^>]*\bid=[\"\'](?:shield[^\"\']*|icwp-wpsf[^\"\']*|wp-emoji[^\"\']*)[\"\'][^>]*>.*?</script>','',txt,flags=re.S|re.I)
            # The emoji settings block is removed above, so its inline loader module
            # would throw on every page; modern browsers render emoji natively.
            txt=re.sub(r'<script\b[^>]*>(?:(?!</script>).)*?wp-emoji-loader\.min\.js\s*</script>','',txt,flags=re.S|re.I)
            txt=re.sub(r'<script\b[^>]*\bid=[\"\']av_googlemaps_framework_globals[\"\'][^>]*>.*?</script>','',txt,flags=re.S|re.I)
            def map_fallback(match):
                anchor=match.group(2)
                # The static fallback is always visible, regardless of visitor preferences.
                anchor=anchor.replace('Maps were disabled by the visitor on this site. Click to open the map in a new window.',
                                      'Open location in Google Maps ↗')
                anchor=re.sub(r'\sclass=[\"\'][^\"\']*[\"\']','',anchor,count=1)
                # Match the archived Contact CSS without activating the theme's map loader.
                return '<div class="gcctc-preserved-map" style="width:50%;margin-left:25%;height:250px;box-sizing:border-box;display:flex;align-items:center;justify-content:center;text-align:center;background:#f8f8f8;padding:20px;">'+anchor+'</div>'
            txt=re.sub(r'(<div\b[^>]*class=[\"\'][^\"\']*avia-google-map-container[^>]*>)(<a\b.*?</a>)(</div>)',map_fallback,txt,flags=re.S|re.I)
            txt=re.sub(r'<a\b[^>]*href=[\"\'][^\"\']*icwp-wpsf[^\"\']*[\"\'][^>]*>.*?</a>','',txt,flags=re.S|re.I)
            txt=re.sub(r'<link\b[^>]*(?:api\.w\.org|wp-json|xmlrpc\.php)[^>]*>','',txt,flags=re.I)
            txt=re.sub(r'<script type=[\"\']speculationrules[\"\']>.*?</script>','',txt,flags=re.S|re.I)
            # Keep the column width measurable when Contact's second Facebook SDK parses the widget.
            if r['path']=='contact/index.html':
                txt=txt.replace('</head>','<style id="gcctc-facebook-width">.av_facebook_widget_wrap .fb-page{display:block}</style>\n</head>',1)
            txt=txt.replace('</body>','<script src="/assets/recovery.js" defer></script>\n</body>')
            mains=re.findall(r'<main\b[^>]*>(.*?)</main>',txt,re.S|re.I)
            title=re.search(r'<title>(.*?)</title>',txt,re.S|re.I)
            fallback=re.search(r'<div\b[^>]*id=[\"\']main[\"\'][^>]*>(.*?)(?:<div\b[^>]*id=[\"\']footer[\"\'])',txt,re.S|re.I)
            pages.append({'url':mapping[r['url']],'title':html.unescape(title.group(1)) if title else mapping[r['url']],'text':clean_text(' '.join(mains) if mains else fallback.group(1) if fallback else txt)})
        target.write_text(txt,encoding='utf-8')
    template=SITE/'about-us/index.html'
    if template.exists():
        txt=template.read_text(encoding='utf-8')
        search=re.sub(r'(<main\b[^>]*>).*?(</main>)',r'\1<section aria-labelledby="search-heading"><h1 id="search-heading">Search</h1><p id="search-status" role="status">Enter a search term.</p><div id="search-results"></div><noscript>Search requires JavaScript. Please use the navigation menu to browse the site.</noscript></section>\2',txt,count=1,flags=re.S|re.I)
        search=re.sub(r'<title>.*?</title>','<title>Search – Gold Coast Clay Target Club</title>',search,count=1,flags=re.S)
        search=re.sub(r'<link\b[^>]*rel=[\"\']canonical[\"\'][^>]*>','',search,flags=re.I)
        search=re.sub(r'<meta\b[^>]*property=[\"\']og:(?:url|title)[\"\'][^>]*>','',search,flags=re.I)
        (SITE/'search').mkdir(exist_ok=True);(SITE/'search/index.html').write_text(search,encoding='utf-8')
        missing=re.sub(r'(<main\b[^>]*>).*?(</main>)',r'\1<h1>Page not found</h1><p>This page could not be recovered from the original website.</p><p><a href="/">Return to the home page</a> or use the navigation menu.</p>\2',txt,count=1,flags=re.S|re.I)
        (SITE/'404.html').write_text(missing,encoding='utf-8')
    assets=SITE/'assets';assets.mkdir(exist_ok=True)
    (assets/'search-index.json').write_text(json.dumps(list({p['url']:p for p in pages}.values()),ensure_ascii=False),encoding='utf-8')
    (assets/'recovery.js').write_bytes((ROOT/'scripts/recovery-client.js').read_bytes())
    (ARCHIVE/'url-map.json').write_text(json.dumps(mapping,indent=2),encoding='utf-8')
    (ARCHIVE/'forms.json').write_text(json.dumps(forms,indent=2),encoding='utf-8')
    (ARCHIVE/'external-links.json').write_text(json.dumps(sorted(external),indent=2),encoding='utf-8')
    (ARCHIVE/'failures.json').write_text(json.dumps([r for r in records if r.get('status')!=200],indent=2),encoding='utf-8')
    print(f'Prepared {len(set(mapping.values()))} local URLs and {len(pages)} searchable HTML responses.')

if __name__=='__main__':main()
