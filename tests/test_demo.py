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

    def test_separate_interface_routes_and_private_assets(self):
        for route, own, absent in (
            ('/', 'A clearer path', 'id="staff-login"'),
            ('/demo', 'A clearer path', 'id="complaint-form"'),
            ('/demo/submit', 'id="complaint-form"', 'id="staff-login"'),
            ('/demo/track', 'id="track-form"', 'id="complaint-form"'),
            ('/demo/staff', 'id="staff-login"', 'id="track-form"'),
            ('/research', 'NYC311 research', 'id="staff-login"'),
        ):
            response = self.client.get(route)
            self.assertEqual(response.status_code, 200)
            self.assertIn(own, response.text)
            self.assertNotIn(absent, response.text)
            self.assertIn("frame-ancestors 'none'", response.headers['content-security-policy'])
            self.assertNotIn(self.key, response.text)
        self.assertEqual(self.client.get('/demo.css').status_code, 200)
        self.assertEqual(self.client.get('/demo.js').status_code, 200)
        self.assertEqual(self.client.get('/data/state/demo-staff-key.txt').status_code, 404)

    def test_assignment_lifecycle_filter_history_and_restart(self):
        record = self.submit()
        number = record['tracking_number']
        self.assertIsNone(record['assigned_team'])
        self.assertEqual(len(record['assignment_history']), 1)
        for version, team in enumerate(('Road Maintenance', 'General Services', None), start=1):
            response = self.client.post('/api/demo/staff/assignment', headers=self.staff, json=dict(
                tracking_number=number, assigned_team=team, expected_version=version, note='Fictional assignment reason.'))
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()['assigned_team'], team)
            expected = 1 if team is None else 0
            self.assertEqual(self.client.get('/api/demo/staff/complaints?unassigned_only=true', headers=self.staff).json()['total'], expected)
        tracked = self.client.post('/api/demo/track', headers=self.headers, json=dict(tracking_number=number)).json()
        self.assertEqual(tracked['status'], 'Submitted')
        self.assertEqual(len(tracked['assignment_history']), 4)
        self.assertEqual(tracked['assignment_history'][2]['previous_team'], 'Road Maintenance')
        self.assertEqual(tracked['assignment_history'][2]['assigned_team'], 'General Services')
        other = TestClient(create_app(self.root/'absent', self.root/'reviews.sqlite3', staff_key=self.key))
        try:
            headers = {'X-Review-Token': other.get('/api/session').json()['review_token']}
            self.assertEqual(other.post('/api/demo/track', headers=headers, json=dict(tracking_number=number)).json()['assignment_history'], tracked['assignment_history'])
        finally:
            other.close()

    def test_assignment_authorization_validation_and_shared_version(self):
        record = self.submit()
        body = dict(tracking_number=record['tracking_number'], assigned_team='Road Maintenance', expected_version=1, note='Fictional assignment reason.')
        url = '/api/demo/staff/assignment'
        self.assertEqual(self.client.post(url, headers=self.headers, json=body).status_code, 403)
        self.assertEqual(self.client.post(url, headers=dict(self.staff, Origin='https://outside.invalid'), json=body).status_code, 403)
        self.assertEqual(self.client.post(url, headers=self.staff, json=dict(body, assigned_team='Invented organization')).status_code, 422)
        self.assertEqual(self.client.post(url, headers=self.staff, json=dict(body, note='    ')).status_code, 422)
        self.assertEqual(self.client.post(url, headers=self.staff, json=body).status_code, 200)
        self.assertEqual(self.client.post(url, headers=self.staff, json=body).status_code, 409)
        self.assertEqual(self.client.post(url, headers=self.staff, json=dict(body, expected_version=2)).status_code, 409)
        status = dict(tracking_number=record['tracking_number'], status='In review', note='Fictional status reason.', expected_version=1)
        self.assertEqual(self.client.post('/api/demo/staff/status', headers=self.staff, json=status).status_code, 409)
        self.assertEqual(self.client.post('/api/demo/staff/status', headers=self.staff, json=dict(status, expected_version=2)).status_code, 200)
        self.assertEqual(self.client.post(url, headers=self.staff, json=dict(body, assigned_team='Street Lighting', expected_version=2)).status_code, 409)
        tracked = self.client.post('/api/demo/track', headers=self.headers, json=dict(tracking_number=record['tracking_number'])).json()
        self.assertEqual(tracked['assigned_team'], 'Road Maintenance')
        self.assertEqual(len(tracked['assignment_history']), 2)

    def test_unassigned_filter_applies_before_pagination(self):
        records = [self.submit() for _ in range(4)]
        for record in records[::2]:
            response = self.client.post('/api/demo/staff/assignment', headers=self.staff, json=dict(
                tracking_number=record['tracking_number'], assigned_team='Street Lighting',
                expected_version=1, note='Fictional routing test.'))
            self.assertEqual(response.status_code, 200)
        expected = {record['tracking_number'] for record in records[1::2]}
        found = set()
        for offset in range(3):
            response = self.client.get(
                f'/api/demo/staff/complaints?unassigned_only=true&limit=1&offset={offset}', headers=self.staff)
            self.assertEqual(response.status_code, 200)
            page = response.json()
            self.assertEqual(page['total'], 2)
            self.assertEqual(len(page['records']), 1 if offset < 2 else 0)
            for record in page['records']:
                self.assertIsNone(record['assigned_team'])
                found.add(record['tracking_number'])
        self.assertEqual(found, expected)
        self.assertEqual(self.client.get('/api/demo/staff/complaints', headers=self.staff).json()['total'], 4)

    def test_legacy_database_migration_preserves_records(self):
        import sqlite3
        from resolveai.demo import DemoStore
        path = self.root/'legacy.sqlite3'
        number = 'DEMO-'+'A'*24
        with sqlite3.connect(path) as db:
            db.execute('CREATE TABLE complaints (tracking_number TEXT PRIMARY KEY,title TEXT,category TEXT,description TEXT,location TEXT,status TEXT,version INTEGER,created_utc TEXT)')
            db.execute('CREATE TABLE updates (id INTEGER PRIMARY KEY,tracking_number TEXT,status TEXT,note TEXT,created_utc TEXT)')
            db.execute('INSERT INTO complaints VALUES (?,?,?,?,?,?,?,?)', (number,'Fictional legacy','Other','Fictional legacy record','', 'In review',2,'2026-12-17T00:00:00Z'))
            db.execute('INSERT INTO updates VALUES (1,?,?,?,?)', (number,'In review','Fictional existing history','2026-12-17T00:00:00Z'))
        db.close()
        store = DemoStore(path, self.key)
        with store.connect() as db:
            detail = store.detail(db, number)
        self.assertEqual(detail['status'], 'In review')
        self.assertEqual(detail['version'], 2)
        self.assertEqual(len(detail['history']), 1)
        self.assertIsNone(detail['assigned_team'])
        self.assertIsNone(detail['city'])
        self.assertIsNone(detail['demo_area'])
        self.assertEqual(detail['assignment_history'], [])
        DemoStore(path, self.key)  # A second startup must not repeat or fail the migration.

    def test_lahore_complete_workflow_and_generic_compatibility(self):
        generic = self.submit()
        self.assertIsNone(generic['city'])
        self.assertIsNone(generic['demo_area'])
        response = self.client.post('/api/demo/complaints', headers=self.headers, json=dict(
            self.body, category='Non Collection of Waste', city='Another city', demo_area='An invented real area'))
        self.assertEqual(response.status_code, 201)
        record = response.json()
        self.assertEqual((record['city'], record['demo_area']), ('Lahore', 'Fictional Lahore Demo Area'))
        number = record['tracking_number']
        self.assertIsNone(record['assigned_team'])
        assigned = self.client.post('/api/demo/staff/assignment', headers=self.staff, json=dict(
            tracking_number=number, assigned_team='Waste Collection Demo Team',
            expected_version=1, note='Fictional Lahore collection assignment.'))
        self.assertEqual(assigned.status_code, 200)
        queue = self.client.get('/api/demo/staff/complaints?unassigned_only=true', headers=self.staff).json()
        self.assertEqual([r['tracking_number'] for r in queue['records']], [generic['tracking_number']])
        for version, status in enumerate(('In review', 'In progress', 'Resolved'), start=2):
            updated = self.client.post('/api/demo/staff/status', headers=self.staff, json=dict(
                tracking_number=number, status=status, expected_version=version, note='Fictional Lahore progress update.'))
            self.assertEqual(updated.status_code, 200)
        with TestClient(create_app(self.root/'absent', self.root/'reviews.sqlite3', staff_key=self.key)) as restarted:
            headers = {'X-Review-Token': restarted.get('/api/session').json()['review_token']}
            detail = restarted.post('/api/demo/track', headers=headers, json=dict(tracking_number=number)).json()
        self.assertEqual(detail['status'], 'Resolved')
        self.assertEqual(detail['city'], 'Lahore')
        self.assertEqual(detail['demo_area'], 'Fictional Lahore Demo Area')
        self.assertEqual(detail['assigned_team'], 'Waste Collection Demo Team')
        self.assertEqual(len(detail['history']), 4)
        self.assertEqual(len(detail['assignment_history']), 2)
        self.assertFalse((self.root/'absent').exists())
        self.assertEqual(self.client.get('/api/summary').status_code, 503)

    def test_lahore_unclear_location_stays_in_review_and_unassigned(self):
        response = self.client.post('/api/demo/complaints', headers=self.headers, json=dict(
            self.body, title='Fictional Lahore unclear location', category='Non Collection of Waste', location='',
            description='Demo only: garbage was not collected somewhere near the fictional market.'))
        self.assertEqual(response.status_code, 201)
        record = response.json()
        number = record['tracking_number']
        note = 'The fictional location needs clarification before assignment.'
        response = self.client.post('/api/demo/staff/status', headers=self.staff, json=dict(
            tracking_number=number, status='In review', note=note, expected_version=1))
        self.assertEqual(response.status_code, 200)
        response = self.client.get('/api/demo/staff/complaints?unassigned_only=true', headers=self.staff)
        self.assertEqual(response.status_code, 200)
        queue = response.json()
        self.assertEqual(queue['total'], 1)
        self.assertEqual(queue['records'][0]['tracking_number'], number)
        self.assertEqual(queue['records'][0]['status'], 'In review')
        self.assertIsNone(queue['records'][0]['assigned_team'])
        with TestClient(create_app(self.root/'absent', self.root/'reviews.sqlite3', staff_key=self.key)) as restarted:
            headers = {'X-Review-Token': restarted.get('/api/session').json()['review_token']}
            response = restarted.post('/api/demo/track', headers=headers, json=dict(tracking_number=number))
            self.assertEqual(response.status_code, 200)
            detail = response.json()
        self.assertEqual(detail['status'], 'In review')
        self.assertEqual(detail['location'], '')
        self.assertEqual(detail['city'], 'Lahore')
        self.assertEqual(detail['demo_area'], 'Fictional Lahore Demo Area')
        self.assertIsNone(detail['assigned_team'])
        self.assertEqual(detail['assignment_history'], record['assignment_history'])
        self.assertEqual(detail['history'][0], record['history'][0])
        self.assertEqual([event['status'] for event in detail['history']], ['Submitted', 'In review'])
        self.assertEqual(detail['history'][-1]['note'], note)
        self.assertEqual(detail['version'], 2)

    def test_repeated_lahore_reports_keep_independent_versions_and_histories(self):
        body = dict(self.body, title='Fictional repeated Lahore waste report',
                    category='Non Collection of Waste', location='Imaginary market entrance',
                    description='Demo only: household waste remains at the same imaginary market entrance.')
        records = []
        for _ in range(2):
            response = self.client.post('/api/demo/complaints', headers=self.headers, json=body)
            self.assertEqual(response.status_code, 201)
            records.append(response.json())
        first, second = records
        a, b = first['tracking_number'], second['tracking_number']
        self.assertNotEqual(a, b)
        for record in records:
            self.assertEqual(record['status'], 'Submitted')
            self.assertIsNone(record['assigned_team'])
            self.assertEqual(record['city'], 'Lahore')
            self.assertEqual(record['version'], 1)
            self.assertEqual(len(record['history']), 1)
            self.assertEqual(len(record['assignment_history']), 1)
        response = self.client.post('/api/demo/staff/assignment', headers=self.staff, json=dict(
            tracking_number=a, assigned_team='Waste Collection Demo Team', expected_version=1,
            note='Fictional collection team assigned to this report only.'))
        self.assertEqual(response.status_code, 200)
        response = self.client.post('/api/demo/staff/status', headers=self.staff, json=dict(
            tracking_number=a, status='In review', expected_version=2,
            note='Possible repeat report; this fictional complaint is reviewed separately.'))
        self.assertEqual(response.status_code, 200)
        updated_first = response.json()
        self.assertEqual(updated_first['status'], 'In review')
        self.assertEqual(updated_first['assigned_team'], 'Waste Collection Demo Team')
        self.assertEqual(updated_first['version'], 3)
        self.assertEqual(len(updated_first['history']), 2)
        self.assertEqual(len(updated_first['assignment_history']), 2)
        self.assertEqual(updated_first['history'][0], first['history'][0])
        self.assertEqual(updated_first['assignment_history'][0], first['assignment_history'][0])
        response = self.client.post('/api/demo/track', headers=self.headers, json=dict(tracking_number=b))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), second)  # Every field/history remains unchanged.
        queue = self.client.get('/api/demo/staff/complaints', headers=self.staff)
        self.assertEqual(queue.status_code, 200)
        self.assertEqual(queue.json()['total'], 2)
        self.assertEqual({r['tracking_number'] for r in queue.json()['records']}, {a, b})
        filtered = self.client.get('/api/demo/staff/complaints?unassigned_only=true', headers=self.staff)
        self.assertEqual(filtered.status_code, 200)
        self.assertEqual(filtered.json()['total'], 1)
        self.assertEqual([r['tracking_number'] for r in filtered.json()['records']], [b])
        self.assertNotIn(b, str(updated_first))
        self.assertNotIn(a, str(second))
        with TestClient(create_app(self.root/'absent', self.root/'reviews.sqlite3', staff_key=self.key)) as restarted:
            headers = {'X-Review-Token': restarted.get('/api/session').json()['review_token']}
            for number, expected in ((a, updated_first), (b, second)):
                response = restarted.post('/api/demo/track', headers=headers, json=dict(tracking_number=number))
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json(), expected)

    def test_lahore_wrong_service_type_remains_unassigned_for_manual_review(self):
        body = dict(self.body, title='Fictional pothole in waste category',
                    category='Non Collection of Waste', location='Imaginary park entrance',
                    description='Demo only: a pothole needs road repair near the imaginary park; this is not a missed waste collection.')
        response = self.client.post('/api/demo/complaints', headers=self.headers, json=body)
        self.assertEqual(response.status_code, 201)
        initial = response.json()
        self.assertEqual(initial['status'], 'Submitted')
        self.assertIsNone(initial['assigned_team'])
        number = initial['tracking_number']
        note = 'This fictional report describes a pothole, outside the Lahore waste pilot. No official referral has been made.'
        response = self.client.post('/api/demo/staff/status', headers=self.staff, json=dict(
            tracking_number=number, status='In review', expected_version=1, note=note))
        self.assertEqual(response.status_code, 200)
        reviewed = response.json()
        response = self.client.get('/api/demo/staff/complaints?unassigned_only=true', headers=self.staff)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['total'], 1)
        self.assertEqual(response.json()['records'][0]['tracking_number'], number)
        self.assertEqual(response.json()['records'][0]['status'], 'In review')
        self.assertIsNone(response.json()['records'][0]['assigned_team'])
        with TestClient(create_app(self.root/'absent', self.root/'reviews.sqlite3', staff_key=self.key)) as restarted:
            headers = {'X-Review-Token': restarted.get('/api/session').json()['review_token']}
            response = restarted.post('/api/demo/track', headers=headers, json=dict(tracking_number=number))
            self.assertEqual(response.status_code, 200)
            detail = response.json()
        self.assertEqual(detail, reviewed)
        for field, value in body.items():
            self.assertEqual(detail[field], value)  # No silent reclassification or text editing.
        self.assertEqual((detail['city'], detail['demo_area']), ('Lahore', 'Fictional Lahore Demo Area'))
        self.assertEqual(detail['status'], 'In review')
        self.assertEqual(detail['version'], 2)
        self.assertIsNone(detail['assigned_team'])
        self.assertEqual(detail['assignment_history'], initial['assignment_history'])
        self.assertEqual(detail['history'][0], initial['history'][0])
        self.assertEqual([event['status'] for event in detail['history']], ['Submitted', 'In review'])
        self.assertEqual(detail['history'][-1]['note'], note)
        self.assertEqual(self.client.get('/api/summary').status_code, 503)
        self.assertFalse((self.root/'absent').exists())

    def test_lahore_disputed_resolution_reopens_without_losing_history(self):
        body = dict(self.body, title='Fictional Lahore disputed resolution',
                    category='Non Collection of Waste', location='Imaginary park entrance',
                    description='Demo only: household waste remains at an imaginary park entrance in the fictional area.')
        response = self.client.post('/api/demo/complaints', headers=self.headers, json=body)
        self.assertEqual(response.status_code, 201)
        number = response.json()['tracking_number']
        response = self.client.post('/api/demo/staff/assignment', headers=self.staff, json=dict(
            tracking_number=number, assigned_team='Waste Collection Demo Team', expected_version=1,
            note='Fictional collection team assigned for dispute scenario.'))
        self.assertEqual(response.status_code, 200)
        for version, status in enumerate(('In review', 'In progress', 'Resolved'), start=2):
            response = self.client.post('/api/demo/staff/status', headers=self.staff, json=dict(
                tracking_number=number, status=status, expected_version=version,
                note=f'Fictional dispute test: staff recorded {status}; no real collection is claimed.'))
            self.assertEqual(response.status_code, 200)
        resolved = response.json()
        self.assertEqual(resolved['status'], 'Resolved')
        self.assertEqual(resolved['version'], 5)
        reopen = dict(tracking_number=number, status='In review', expected_version=5,
                      note='Reopened for review: the tester reports that the fictional waste remains after the recorded resolution.')
        url = '/api/demo/staff/status'
        self.assertEqual(self.client.post(url, headers=self.headers, json=reopen).status_code, 403)
        self.assertEqual(self.client.post(url, headers=self.staff, json=dict(reopen, note='    ')).status_code, 422)
        self.assertEqual(self.client.post(url, headers=self.staff, json=dict(reopen, expected_version=4)).status_code, 409)
        self.assertEqual(self.client.post(url, headers=self.staff, json=dict(reopen, status='In progress')).status_code, 409)
        response = self.client.post('/api/demo/track', headers=self.headers, json=dict(tracking_number=number))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), resolved)  # Rejected attempts do not change either history.
        response = self.client.post(url, headers=self.staff, json=reopen)
        self.assertEqual(response.status_code, 200)
        reopened = response.json()
        self.assertEqual(reopened['status'], 'In review')
        self.assertEqual(reopened['version'], 6)
        self.assertEqual(reopened['tracking_number'], number)
        self.assertEqual(reopened['assigned_team'], 'Waste Collection Demo Team')
        self.assertEqual(reopened['history'][:-1], resolved['history'])
        self.assertEqual([e['status'] for e in reopened['history']],
                         ['Submitted', 'In review', 'In progress', 'Resolved', 'In review'])
        self.assertEqual(reopened['history'][-1]['note'], reopen['note'])
        self.assertEqual(reopened['assignment_history'], resolved['assignment_history'])
        for field, value in body.items():
            self.assertEqual(reopened[field], value)
        self.assertEqual((reopened['city'], reopened['demo_area']), ('Lahore', 'Fictional Lahore Demo Area'))
        with TestClient(create_app(self.root/'absent', self.root/'reviews.sqlite3', staff_key=self.key)) as restarted:
            headers = {'X-Review-Token': restarted.get('/api/session').json()['review_token']}
            response = restarted.post('/api/demo/track', headers=headers, json=dict(tracking_number=number))
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), reopened)

    def test_migration_of_assigned_generic_record_does_not_invent_lahore(self):
        from resolveai.demo import DemoStore
        record = self.submit()
        number = record['tracking_number']
        self.client.post('/api/demo/staff/assignment', headers=self.staff, json=dict(
            tracking_number=number, assigned_team='Road Maintenance', expected_version=1,
            note='Fictional existing assignment.'))
        path = self.root/'demo-complaints.sqlite3'
        store = DemoStore(path, self.key)
        with store.connect() as db:
            before = store.detail(db, number)
            db.execute('ALTER TABLE complaints DROP COLUMN city')
            db.execute('ALTER TABLE complaints DROP COLUMN demo_area')
        migrated = DemoStore(path, self.key)
        with migrated.connect() as db:
            after = migrated.detail(db, number)
        self.assertEqual(after, before)


if __name__ == '__main__':
    unittest.main()
