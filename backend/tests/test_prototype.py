"""Synthetic fixtures only; never presented as genuine municipal records."""
import hashlib
import json
import tempfile
import subprocess
import sys
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from resolveai.app import create_app
from resolveai.core import Snapshot, flags, interval_hours, evaluate_baselines


def fixture(directory):
    rows = [
        dict(unique_key='test-1',created_date='2025-01-01T01:00:00',closed_date='2025-01-02T01:00:00',status='Closed'),
        dict(unique_key='test-2',created_date='2025-01-22T01:00:00',closed_date='2025-01-23T01:00:00',status='Closed'),
        dict(unique_key='test-3',created_date='2025-01-23T01:00:00',closed_date='2025-01-24T01:00:00',status='Pending'),
        dict(unique_key='test-4',created_date='2025-01-24T01:00:00',status='Pending'),
        dict(unique_key='test-5',created_date='2025-01-01T01:00:00',closed_date='2025-01-25T01:00:00',status='Closed'),
    ]
    for row in rows:
        row.update(agency='DOT',complaint_type='Street Condition',descriptor='Pothole',resolution_description='Synthetic test description')
    raw=json.dumps(rows).encode()
    (directory/'records.json').write_bytes(raw)
    (directory/'provenance.json').write_text(json.dumps(dict(sha256_saved_json=hashlib.sha256(raw).hexdigest(),row_count=len(rows),retrieved_at_utc='2026-12-17T00:00:00Z')))
    return rows


class PrototypeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.directory=Path(self.temp.name)
        self.rows=fixture(self.directory)
        self.snapshot=Snapshot(self.directory)
        self.client=TestClient(create_app(self.directory,self.directory/'reviews.sqlite3'))

    def tearDown(self):
        self.client.close(); self.temp.cleanup()

    def test_import_does_not_initialize_local_storage(self):
        # A fresh interpreter avoids the already cached test module.
        subprocess.run([sys.executable, "-c", """
from unittest.mock import patch
with patch("resolveai.demo.DemoStore") as store, patch("resolveai.core.Snapshot") as snapshot:
    import resolveai.app
    store.assert_not_called()
    snapshot.assert_not_called()
"""], cwd=Path(__file__).resolve().parents[1], check=True)

    def test_pending_date_excluded_and_missing_not_zero(self):
        self.assertIn('nonclosed_with_closure_date',flags(self.rows[2]))
        self.assertIsNone(interval_hours(self.rows[2]))
        self.assertIsNone(interval_hours(self.rows[3]))
        self.assertEqual(interval_hours(self.rows[0]),24)

    def test_invalid_and_negative_dates_excluded(self):
        row=dict(self.rows[0],closed_date='2024-01-01')
        self.assertIn('closure_before_creation',flags(row)); self.assertIsNone(interval_hours(row))
        row['closed_date']='nonsense'
        self.assertIn('invalid_closure',flags(row)); self.assertIsNone(interval_hours(row))

    def test_checksum_tampering_fails(self):
        (self.directory/'records.json').write_text('[]')
        with self.assertRaises(ValueError): Snapshot(self.directory)

    def test_baseline_no_postcutoff_training_labels(self):
        report=evaluate_baselines(self.snapshot)
        self.assertEqual(report['train_records'],1)
        self.assertEqual(report['test_records'],1)
        self.assertEqual(report['other_closed_records_excluded'],1)
        self.assertEqual(report['test_mae_hours_global_median'],0)

    def test_summary_and_filters(self):
        summary=self.client.get('/api/summary').json()
        self.assertEqual(summary['records'],5)
        self.assertEqual(summary['eligible_closed_records'],3)
        self.assertEqual(self.client.get('/api/records?status=Pending').json()['total'],2)
        self.assertEqual(self.client.get('/api/records?flagged=true').json()['total'],1)
        self.assertEqual(self.client.get('/api/records?limit=999').status_code,400)
        self.assertEqual(self.client.get('/api/records?offset=-1').status_code,400)

    def test_human_review_requires_token_and_origin(self):
        body=dict(request_id='test-3',decision='needs_followup',note='Synthetic review note')
        self.assertEqual(self.client.post('/api/reviews',json=body).status_code,403)
        token=self.client.get('/api/session').json()['review_token']
        headers={'X-Review-Token':token}
        self.assertEqual(self.client.post('/api/reviews',json=body,headers=dict(headers,Origin='https://outside.invalid')).status_code,403)
        result=self.client.post('/api/reviews',json=body,headers=headers)
        self.assertEqual(result.status_code,200)
        self.assertFalse(result.json()['agency_record_changed'])
        self.assertEqual(len(self.client.get('/api/reviews').json()),1)
        self.assertEqual(self.snapshot.rows,self.rows)
        body['request_id']='test-1'
        self.assertEqual(self.client.post('/api/reviews',json=body,headers=headers).status_code,400)

    def test_missing_data_health_and_errors(self):
        client=TestClient(create_app(self.directory/'absent',self.directory/'other.sqlite3'))
        self.assertFalse(client.get('/health').json()['data_loaded'])
        self.assertEqual(client.get('/api/summary').status_code,503)
        client.close()

    def test_host_headers_and_static_files(self):
        self.assertEqual(self.client.get('/health',headers={'host':'outside.invalid'}).status_code,400)
        response=self.client.get('/health')
        self.assertIn('frame-ancestors',response.headers['content-security-policy'])
        self.assertEqual(self.client.get('/app.js').status_code,404)
        self.assertEqual(self.client.get('/style.css').status_code,404)


if __name__=='__main__': unittest.main()
