"""Recover unavailable public pages from dated Internet Archive snapshots.

Never overwrite an existing live capture. Each fallback carries its archive
timestamp and retrieval URL in the same checksum inventory.
"""
import argparse
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import quote,urlsplit
from urllib.request import urlopen
from recover import ROOT,ARCHIVE,BASE,normal,local_path,write_json,Discovery,ASSET_EXT
from verify import REQUIRED

def get(url):
    with urlopen(url,timeout=50) as r:return r.read(),r.headers.get('Content-Type','')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('urls',nargs='*');args=ap.parse_args()
    records=json.loads((ARCHIVE/'inventory.json').read_text(encoding='utf-8'))
    existing={r['url'] for r in records if r.get('status')==200}
    candidates=args.urls or [BASE.rstrip('/')+r for r in REQUIRED]
    # Current public sitemap entries include historical public posts as well.
    if not args.urls:
        import xml.etree.ElementTree as ET
        for p in (ARCHIVE/'original').glob('wp-sitemap-posts-*.xml'):
            for e in ET.fromstring(p.read_bytes()).iter():
                if e.tag.endswith('loc') and e.text:candidates.append(e.text)
        for r in records:
            if r.get('status')==200 and 'text/html' in r.get('content_type',''):
                p=Discovery(r['final_url']);p.feed((ROOT/r['original_path']).read_text(encoding='utf-8',errors='replace'))
                candidates.extend(u for u in p.links if Path(urlsplit(u).path).suffix.lower() not in ASSET_EXT)
    # Earlier runs are provenance evidence; append this run rather than replace them.
    log=ARCHIVE/'archive-recovery.json'
    earlier=json.loads(log.read_text(encoding='utf-8')) if log.exists() else []
    results=[]
    for source in dict.fromkeys(candidates):
        source=normal(source)
        if source in existing:continue
        query='https://archive.org/wayback/available?url='+quote(source,safe='')+'&timestamp=20261209'
        try:
            data,_=get(query);info=json.loads(data)
            snapshot=info.get('archived_snapshots',{}).get('closest')
            if not snapshot or not snapshot.get('available') or str(snapshot.get('status','200'))!='200':
                # Availability can miss captures that the public CDX index lists.
                cdx='https://web.archive.org/cdx/search/cdx?url='+quote(source,safe='')+'&output=json&filter=statuscode:200&limit=-1&fl=timestamp,original,mimetype'
                index,_=get(cdx);rows=json.loads(index)
                snapshot={'timestamp':rows[-1][0],'available':True} if len(rows)>1 else None
                if not snapshot:
                    results.append({'source':source,'status':'not_archived'});print('No archive:',source,flush=True);continue
            timestamp=snapshot['timestamp']
            # The id_ replay modifier returns original bytes without a toolbar.
            archived='https://web.archive.org/web/'+timestamp+'id_/'+source
            body,ct=get(archived)
            if 'Access Restricted' in body[:5000].decode('utf-8',errors='replace'):
                raise RuntimeError('Snapshot is an access-restriction page')
            path=local_path(source,ct);orig=Path('archive/original')/path
            dest=ROOT/orig;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(body)
            record={'url':source,'final_url':source,'status':200,'content_type':ct,'path':path.as_posix(),'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest(),'original_path':orig.as_posix(),'provenance':'internet_archive','archive_timestamp':timestamp,'retrieved_from':archived,'retrieved_at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
            records=[r for r in records if r['url']!=source]+[record]
            write_json(ARCHIVE/'inventory.json',records);existing.add(source)
            results.append({'source':source,'status':'recovered','archive_timestamp':timestamp,'retrieved_from':archived})
            print('Recovered',source,'from',timestamp,flush=True)
        except Exception as e:
            results.append({'source':source,'status':'failed','error':str(e)});print('Archive failed:',source,str(e),flush=True)
        write_json(log,earlier+results)
        time.sleep(2)
    write_json(log,earlier+results)

if __name__=='__main__':main()
