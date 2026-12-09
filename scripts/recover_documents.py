"""Recover specific published binary files (PDFs, images) with explicit provenance.

Each URL gets one origin request. If the origin does not return a valid file,
the latest Internet Archive capture listed with HTTP 200 is fetched with the
id_ modifier (original bytes, no replay toolbar). A PDF must start with the PDF
signature; any other file must not be an HTML/text error page. Existing inventory records are never overwritten, and
nothing is retried in a loop. Requests are sequential and spaced.

Usage: python scripts/recover_documents.py [--note TEXT] URL [URL ...]
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import re
import time
from urllib.error import HTTPError
from urllib.parse import quote, unquote, urlsplit
from urllib.request import Request, urlopen
from recover import ROOT, ARCHIVE, ASSET_EXT, normal, internal, local_path, write_json

UA = {'User-Agent': 'GCCTC-Authorised-Preservation/1.0', 'Accept-Encoding': 'identity'}
GAP_SECONDS = 5
# Text resources belong under archive/original and are rebuilt by prepare.py.
TEXT_EXT = {'.css', '.js', '.svg'}


def valid(url, ctype, body):
    if url.lower().endswith('.pdf'):
        return body.startswith(b'%PDF-')
    return bool(body) and not ctype.lower().startswith(('text/html', 'text/plain'))


def get(url, timeout=90):
    with urlopen(Request(url, headers=UA), timeout=timeout) as r:
        return r.status, r.headers.get('Content-Type', ''), r.read(), r.url


def destination(url, ctype=''):
    """Reject ambiguous Windows paths and keep all writes inside the site root."""
    decoded = unquote(urlsplit(url).path)
    if '\\' in decoded or any(part in ('.', '..') for part in decoded.split('/')):
        raise ValueError('unsafe recovery URL path')
    path = local_path(url, ctype)
    site = (ROOT / 'site').resolve()
    target = (site / path).resolve()
    if not target.is_relative_to(site):
        raise ValueError('recovery destination escapes site directory')
    return path, target


def from_origin(url):
    try:
        status, ctype, body, final_url = get(url)
    except HTTPError as e:
        return None, f'origin HTTP {e.code}'
    except Exception as e:  # network failures are reported, not retried
        return None, f'origin error: {e}'
    if status == 200 and valid(url, ctype, body):
        # final_url remains the deployable source route used by recover.py's cache.
        # response_url records redirects without moving the recovered file's route.
        return {'status': 200, 'content_type': ctype, 'data': body,
                'provenance': 'origin' if final_url == url else 'origin_redirect',
                'final_url': url, 'response_url': final_url, 'retrieved_from': final_url}, None
    return None, f'origin returned HTTP {status} without a valid file'


def from_archive(url):
    cdx = ('https://web.archive.org/cdx/search/cdx?url=' + quote(url, safe='') +
           '&output=json&filter=statuscode:200&fl=timestamp,mimetype')
    _, _, index, _ = get(cdx, timeout=120)
    rows = json.loads(index or b'[]')[1:]
    if not rows:
        return None, 'no HTTP 200 archive capture listed'
    timestamp = rows[-1][0]
    time.sleep(GAP_SECONDS)
    replay = f'https://web.archive.org/web/{timestamp}id_/{url}'
    _, ctype, body, final_url = get(replay, timeout=180)
    if not valid(url, ctype, body):
        return None, f'archive capture {timestamp} is not a valid file'
    response = urlsplit(final_url)
    actual = re.search(r'/web/(\d{14})(?:id_)?/', response.path) if response.hostname == 'web.archive.org' else None
    return {'status': 200, 'content_type': ctype, 'data': body,
            'provenance': 'internet_archive',
            'requested_archive_timestamp': timestamp,
            'archive_timestamp': actual.group(1) if actual else timestamp if final_url == replay else None,
            'final_url': url, 'response_url': final_url, 'retrieved_from': final_url}, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('urls', nargs='+')
    ap.add_argument('--note', default='', help='Recorded evidence for why this document is in scope')
    args = ap.parse_args()
    inv_path = ARCHIVE / 'inventory.json'
    records = json.loads(inv_path.read_text(encoding='utf-8'))
    existing = {r['url'] for r in records if r.get('status') == 200}
    report = []
    for raw in args.urls:
        url = normal(raw)
        suffix = Path(url or '').suffix.lower()
        if not url or not internal(url) or suffix not in ASSET_EXT or suffix in TEXT_EXT:
            report.append({'url': raw, 'status': 'skipped', 'reason': 'not an internal binary file URL'})
            continue
        if url in existing:
            report.append({'url': url, 'status': 'skipped', 'reason': 'already preserved'})
            continue
        try:
            destination(url)
        except ValueError as e:
            report.append({'url': url, 'status': 'skipped', 'reason': str(e)})
            continue
        result, origin_note = from_origin(url)
        archive_note = None
        if not result:
            time.sleep(GAP_SECONDS)
            try:
                result, archive_note = from_archive(url)
            except Exception as e:
                archive_note = f'archive error: {e}'
        if not result:
            report.append({'url': url, 'status': 'unavailable', 'origin': origin_note, 'archive': archive_note})
            print('UNAVAILABLE', url, origin_note, archive_note, flush=True)
            time.sleep(GAP_SECONDS)
            continue
        data = result.pop('data')
        path, target = destination(url, result['content_type'])
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        record = {'url': url, 'final_url': url, **result, 'path': path.as_posix(), 'bytes': len(data),
                  'sha256': hashlib.sha256(data).hexdigest(), 'original_path': ('site/' + path.as_posix()),
                  'retrieved_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
        if origin_note:
            record['origin_attempt'] = origin_note
        if args.note:
            record['evidence'] = args.note
        # A successful recovery supersedes any earlier failure record for this URL.
        records = [r for r in records if r['url'] != url] + [record]
        existing.add(url)
        write_json(inv_path, records)
        report.append({'url': url, 'status': 'recovered', 'provenance': record['provenance'],
                       'archive_timestamp': record.get('archive_timestamp'), 'sha256': record['sha256']})
        print('RECOVERED', url, record['provenance'], record.get('archive_timestamp', ''), flush=True)
        time.sleep(GAP_SECONDS)
    log = ARCHIVE / 'document-recovery.json'
    previous = json.loads(log.read_text(encoding='utf-8')) if log.exists() else []
    stamp = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    write_json(log, previous + [{'run_at_utc': stamp, 'note': args.note, 'results': report}])


if __name__ == '__main__':
    main()
