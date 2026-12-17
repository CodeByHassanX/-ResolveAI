"""Fictional demo records in temporary databases only."""
import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from resolveai.app import create_app


class DemoTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.key = 'synthetic-staff-key-for-tests'
        self.client = TestClient(create_app(self.root/'absent', self.root/'reviews.sqlite3', staff_key=self.key))
        self.headers = {'X-Review-Token': self.client.get('/api/session').json()['review_token']}
        self.staff = dict(self.headers, **{'X-Demo-Staff-Key': self.key})
        self.body = dict(title='Fictional demo pothole', category='Pothole', description='Fictional test record, not a genuine municipal complaint.', location='Fictional park')

    def tearDown(self):
        self.client.close()
        self.temp.cleanup()

    def submit(self):
        response = self.client.post('/api/demo/complaints', json=self.body, headers=self.headers)
        self.assertEqual(response.status_code, 201)
        return response.json()

    def test_complete_workflow_and_restart_persistence(self):
        record = self.submit()
        number = record['tracking_number']
        self.assertRegex(number, '^DEMO-[A-F0-9]{24}$')
        self.assertEqual(record['status'], 'Submitted')
        self.assertEqual(record['source'], 'local_demo')
        for version, status in enumerate(('In review', 'In progress', 'Resolved'), start=1):
            result = self.client.post('/api/demo/staff/status', headers=self.staff, json=dict(
                tracking_number=number, status=status, note='Fictional public progress update.', expected_version=version))
            self.assertEqual(result.status_code, 200)
        tracked = self.client.post('/api/demo/track', headers=self.headers, json=dict(tracking_number=number)).json()
        self.assertEqual(tracked['status'], 'Resolved')
        self.assertEqual(len(tracked['history']), 4)
        other = TestClient(create_app(self.root/'absent', self.root/'reviews.sqlite3', staff_key=self.key))
        try:
            headers = {'X-Review-Token': other.get('/api/session').json()['review_token']}
            self.assertEqual(other.post('/api/demo/track', headers=headers, json=dict(tracking_number=number)).json()['status'], 'Resolved')
        finally:
            other.close()
        self.assertEqual(self.client.get('/api/summary').status_code, 503)
        self.assertFalse((self.root/'absent').exists())

    def test_staff_access_and_public_session_separation(self):
        record = self.submit()
        self.assertEqual(self.client.get('/api/demo/staff/complaints').status_code, 403)
        self.assertEqual(self.client.get('/api/demo/staff/complaints', headers=self.headers).status_code, 403)
        self.assertNotIn(self.key, self.client.get('/api/session').text)
        self.assertEqual(self.client.get('/api/demo/staff/complaints', headers=self.staff).json()['total'], 1)
        update = dict(tracking_number=record['tracking_number'], status='In review', note='Fictional update.', expected_version=1)
        self.assertEqual(self.client.post('/api/demo/staff/status', headers=self.headers, json=update).status_code, 403)
        self.assertEqual(self.client.post('/api/demo/staff/status', headers=dict(self.staff, Origin='https://outside.invalid'), json=update).status_code, 403)

    def test_validation_unknown_number_and_random_ids(self):
        a, b = self.submit(), self.submit()
        self.assertNotEqual(a['tracking_number'], b['tracking_number'])
        self.assertEqual(self.client.post('/api/demo/complaints', json=self.body).status_code, 403)
        self.assertEqual(self.client.post('/api/demo/complaints', headers=self.headers, json=dict(self.body, title='     ')).status_code, 422)
        self.assertEqual(self.client.post('/api/demo/track', headers=self.headers, json=dict(tracking_number='DEMO-'+'0'*24)).status_code, 404)
        self.assertEqual(self.client.get('/api/demo/staff/complaints?limit=999', headers=self.staff).status_code, 400)

    def test_transition_conflicts_are_atomic(self):
        record = self.submit()
        update = dict(tracking_number=record['tracking_number'], status='Resolved', note='Fictional update.', expected_version=1)
        self.assertEqual(self.client.post('/api/demo/staff/status', headers=self.staff, json=update).status_code, 409)
        update['status'] = 'In review'
        self.assertEqual(self.client.post('/api/demo/staff/status', headers=self.staff, json=update).status_code, 200)
        update['status'] = 'In progress'
        self.assertEqual(self.client.post('/api/demo/staff/status', headers=self.staff, json=update).status_code, 409)
        detail = self.client.post('/api/demo/track', headers=self.headers, json=dict(tracking_number=record['tracking_number'])).json()
        self.assertEqual(detail['version'], 2)
        self.assertEqual(len(detail['history']), 2)

    def test_malformed_staff_header_is_rejected_not_server_error(self):
        response = self.client.get('/api/demo/staff/complaints', headers=[(b'x-demo-staff-key', b'\xff')])
        self.assertEqual(response.status_code, 403)

    def test_staff_key_persists_without_being_public(self):
        from resolveai.demo import DemoStore
        path = self.root / 'separate-state' / 'demo.sqlite3'
        first = DemoStore(path)
        second = DemoStore(path)
        self.assertEqual(first.staff_key, second.staff_key)
        self.assertGreaterEqual(len(first.staff_key), 32)


if __name__ == '__main__':
    unittest.main()
