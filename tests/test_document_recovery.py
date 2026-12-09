"""Focused regression checks; no public requests or recovered data changes."""
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import recover_documents as recovery

SOURCE = 'https://www.goldcoastclaytargetclub.com/report.pdf'


class DocumentRecoveryTests(unittest.TestCase):
    def test_encoded_windows_traversal_is_rejected(self):
        with self.assertRaises(ValueError):
            recovery.destination('https://www.goldcoastclaytargetclub.com/%2e%2e%5c%2e%2e%5coutside.pdf')

    def test_resolved_destination_cannot_escape_site(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(recovery, 'ROOT', Path(folder)), patch.object(recovery, 'local_path', return_value=Path('../../outside.pdf')):
                with self.assertRaises(ValueError):
                    recovery.destination(SOURCE)

    def test_encoded_filename_stays_inside_site(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(recovery, 'ROOT', Path(folder)):
                _, target = recovery.destination('https://www.goldcoastclaytargetclub.com/uploads/July%20Newsletter.pdf')
                self.assertEqual(target, (Path(folder)/'site/uploads/July Newsletter.pdf').resolve())

    def test_unsafe_url_is_skipped_before_request(self):
        with tempfile.TemporaryDirectory() as folder:
            archive=Path(folder); (archive/'inventory.json').write_text('[]')
            with patch.object(recovery, 'ARCHIVE', archive), patch.object(sys, 'argv', ['recover_documents.py', 'https://www.goldcoastclaytargetclub.com/%2e%2e%5c%2e%2e%5coutside.pdf']), patch.object(recovery, 'from_origin') as request:
                recovery.main()
                request.assert_not_called()
                report=json.loads((archive/'document-recovery.json').read_text())
                self.assertEqual(report[0]['results'][0]['status'], 'skipped')

    def test_get_retains_final_response_url(self):
        response=io.BytesIO(b'%PDF-1.7')
        response.status=200; response.headers={'Content-Type':'application/pdf'}
        response.url='https://cdn.example/new.pdf'
        with patch.object(recovery, 'urlopen', return_value=response):
            self.assertEqual(recovery.get(SOURCE)[3], response.url)

    def test_origin_redirect_has_explicit_provenance(self):
        final='https://cdn.example/new.pdf'
        with patch.object(recovery, 'get', return_value=(200,'application/pdf',b'%PDF-1.7',final)):
            record, error=recovery.from_origin(SOURCE)
        self.assertIsNone(error)
        self.assertEqual(record['final_url'], SOURCE)
        self.assertEqual(record['response_url'], final)
        self.assertEqual(record['retrieved_from'], final)
        self.assertEqual(record['provenance'], 'origin_redirect')

    def test_archived_document_keeps_original_deployment_route(self):
        replay='https://web.archive.org/web/20260710123456id_/'+SOURCE
        responses=[(200,'application/json',b'[["timestamp"],["20260710123456"]]','https://web.archive.org/cdx/search/cdx'),(200,'application/pdf',b'%PDF-1.7',replay)]
        with patch.object(recovery, 'get', side_effect=responses), patch.object(recovery.time, 'sleep'):
            record, _=recovery.from_archive(SOURCE)
        self.assertEqual(recovery.local_path(record['final_url'],record['content_type']),Path('report.pdf'))
        self.assertEqual(record['response_url'],replay)
        self.assertEqual(record['provenance'], 'internet_archive')

    def test_archive_redirect_records_actual_capture(self):
        final='https://web.archive.org/web/20260710123456id_/'+SOURCE
        responses=[(200,'application/json',json.dumps([['timestamp','mimetype'],['20260610000000','application/pdf']]).encode(),'https://web.archive.org/cdx/search/cdx'),(200,'application/pdf',b'%PDF-1.7',final)]
        with patch.object(recovery, 'get', side_effect=responses), patch.object(recovery.time, 'sleep'):
            record, error=recovery.from_archive(SOURCE)
        self.assertIsNone(error)
        self.assertEqual(record['archive_timestamp'], '20260710123456')
        self.assertEqual(record['requested_archive_timestamp'], '20260610000000')
        self.assertEqual(record['retrieved_from'], final)


if __name__=='__main__':unittest.main()
