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

    def test_bilingual_assets_and_urdu_report_persistence(self):
        for url in ('/', '/demo', '/demo/submit', '/demo/staff', '/demo/track', '/research'):
            html = self.client.get(url).text
            self.assertIn('data-language="ur"', html)
            self.assertIn('data-language="en"', html)
            self.assertIn('/languages.css', html)
            self.assertLess(html.index('/i18n.js'), html.rindex('.js" defer'))
        self.assertIn('مسئلہ ابھی تک موجود ہے', self.client.get('/i18n.js').text)
        self.assertIn('[dir=rtl]', self.client.get('/languages.css').text)
        self.body.update(title='فرضی مقام پر کچرا', description='فرضی گلی میں کچرا اب تک موجود ہے۔',
                         category='Non Collection of Waste', location='فرضی پارک')
        row = self.submit()
        for key in self.body:
            self.assertEqual(row[key], self.body[key])
        for status in ('In review', 'Resolved'):
            row = self.staff_change(row, 'status', status=status)
        note = 'فرضی پارک کے پاس کچرا اب بھی موجود ہے۔'
        row = self.review(dict(self.review_payload(row), note=note))
        self.assertEqual(self.tracked(row)['review_history'][0]['note'], note)
        self.assertEqual(row['status'], 'Resolved')
        self.assertEqual(row['city'], 'Lahore')

    def test_staff_analytics_across_filters_assignments_and_reopening(self):
        def queue(**params):
            return self.client.get('/api/demo/staff/complaints', headers=self.staff, params=params).json()

        empty = queue()['analytics']
        self.assertEqual(empty['total'], 0)
        self.assertEqual(list(empty['daily_submissions_utc'].values()), [0]*7)
        first = self.submit()
        second = self.staff_change(self.submit(), 'assignment', assigned_team='Road Maintenance')
        second = self.staff_change(second, 'status', status='In review')
        second = self.staff_change(second, 'status', status='In progress')
        pending = self.review(self.review_payload(self.resolved()))
        overview = queue(limit=1)['analytics']
        filtered = queue(pending_only=True, unassigned_only=True)
        self.assertEqual(filtered['total'], 0)
        self.assertEqual(filtered['pending_count'], 1)
        self.assertEqual(filtered['analytics'], overview)
        self.assertEqual(queue(offset=1, limit=1)['analytics'], overview)
        self.assertEqual(overview['total'], 3)
        self.assertEqual(overview['open'], 2)
        self.assertEqual(overview['status_counts'], {'Submitted': 1, 'In review': 0,
                                                     'In progress': 1, 'Resolved': 1})
        self.assertEqual(overview['open_by_team']['Road Maintenance'], 1)
        self.assertEqual(overview['open_by_team']['Unassigned'], 1)
        self.assertEqual(overview['open_by_team']['Waste Collection Demo Team'], 0)
        self.assertNotIn(first['tracking_number'], str(overview))
        self.assertNotIn(first['description'], str(overview))
        self.staff_change(pending, 'review-decision', resolution_id=pending['resolution_id'],
                          outcome='Reopened')
        self.staff_change(second, 'assignment', assigned_team='General Services')
        result = queue()
        after = result['analytics']
        self.assertEqual(result['pending_count'], 0)
        self.assertEqual(after['open'], 3)
        self.assertEqual(after['status_counts']['Resolved'], 0)
        self.assertEqual(after['open_by_team']['Road Maintenance'], 0)
        self.assertEqual(after['open_by_team']['General Services'], 1)
        self.assertEqual(after['open_by_team']['Waste Collection Demo Team'], 1)
        self.assertEqual(sum(after['open_by_team'].values()), after['open'])
        self.assertEqual(after['daily_submissions_utc'], overview['daily_submissions_utc'])

    def test_analytics_seven_day_window_includes_today_and_zero_days(self):
        import sqlite3
        from datetime import date
        from resolveai.demo import complaint_analytics
        rows = [self.submit() for _ in range(4)]
        with sqlite3.connect(self.root/'demo-complaints.sqlite3') as db:
            for row, stamp in zip(rows, ['2025-12-25T23:59:59Z', '2025-12-26T00:00:00Z',
                                         '2026-01-01T00:00:00Z', '2026-01-01T23:59:59Z']):
                db.execute('UPDATE complaints SET created_utc=? WHERE tracking_number=?',
                           (stamp, row['tracking_number']))
            data = complaint_analytics(db, date(2026, 1, 1))
        db.close()
        self.assertEqual(data['total'], 4)
        self.assertEqual(list(data['daily_submissions_utc'].values()), [1, 0, 0, 0, 0, 0, 2])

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


    def resolved(self, category='Non Collection of Waste', assign=True):
        self.body.update(category=category, title='Fictional missed collection')
        row = self.submit()
        if assign:
            row = self.staff_change(row, 'assignment', assigned_team='Waste Collection Demo Team')
        for status in ('In review', 'Resolved'):
            row = self.staff_change(row, 'status', status=status)
        return row

    def staff_change(self, row, action, **fields):
        payload = dict(tracking_number=row['tracking_number'], expected_version=row['version'],
                       note='Fictional staff update.', **fields)
        response = self.client.post('/api/demo/staff/' + action, headers=self.staff, json=payload)
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def review_payload(self, row, token='a'):
        return dict(tracking_number=row['tracking_number'], resolution_id=row['resolution_id'],
                    expected_version=row['version'], retry_token=token * 32,
                    note='  Fictional waste still at the park.  ')

    def review(self, payload, expected=200):
        response = self.client.post('/api/demo/review-requests', json=payload, headers=self.headers)
        self.assertEqual(response.status_code, expected, response.text)
        return response.json()

    def tracked(self, row):
        return self.client.post('/api/demo/track', headers=self.headers,
                                json={'tracking_number': row['tracking_number']}).json()

    def test_resident_retry_keep_resolved_and_restart(self):
        row = self.resolved()
        payload = self.review_payload(row)
        self.assertTrue(row['can_request_review'])
        pending = self.review(payload)
        self.assertTrue(pending['pending_review'])
        self.assertEqual(pending['version'], row['version'] + 1)
        self.assertEqual(self.review(payload), pending)
        self.assertNotIn('retry_token', str(pending))
        self.review(dict(payload, note='Changed fictional explanation.'), 409)
        self.assertIn('already exists', self.review(dict(payload, retry_token='b'*32), 409)['detail'])
        self.assertEqual(self.tracked(row), pending)
        kept = self.staff_change(pending, 'review-decision', resolution_id=row['resolution_id'],
                                 outcome='Not reopened')
        for result in (pending, kept):
            for field in ('status', 'assigned_team', 'history', 'assignment_history', 'description'):
                self.assertEqual(result[field], row[field])
            self.assertFalse(result['can_request_review'])
            self.assertEqual(len(result['review_history']), 1)
            self.assertEqual(result['review_history'][0]['note'], payload['note'].strip())
        self.assertEqual(kept['version'], pending['version'] + 1)
        self.assertEqual(kept['review_history'][0]['outcome'], 'Not reopened')
        self.assertEqual(kept['review_history'][0]['decision_note'], 'Fictional staff update.')
        self.assertEqual(self.review(payload), kept)
        self.review(self.review_payload(kept, 'c'), 409)
        with TestClient(create_app(self.root/'absent', self.root/'reviews.sqlite3', staff_key=self.key)) as app:
            token = app.get('/api/session').json()['review_token']
            self.assertEqual(app.post('/api/demo/track', headers={'X-Review-Token': token},
                                      json={'tracking_number': row['tracking_number']}).json(), kept)

    def test_review_rejections_leave_histories_untouched(self):
        row = self.resolved()
        payload = self.review_payload(row)
        for note in (' '*30, 'x'*19, 'x'*1001, row['tracking_number']):
            self.review(dict(payload, note=note), 422)
        self.review(dict(payload, tracking_number='DEMO-'+'0'*24), 404)
        self.review(dict(payload, expected_version=1), 409)
        self.assertEqual(self.client.post('/api/demo/review-requests', json=payload,
                         headers=dict(self.headers, Origin='https://outside.invalid')).status_code, 403)
        self.assertEqual(self.tracked(row), row)
        for other in (self.resolved('Pothole'), self.staff_change(row, 'status', status='In review')):
            self.assertFalse(other['can_request_review'])
            self.review(self.review_payload(other), 409)
            self.assertEqual(self.tracked(other), other)

    def test_staff_and_manual_reopening_preserve_cycles(self):
        row = self.resolved()
        first = self.review(self.review_payload(row))
        reopened = self.staff_change(first, 'review-decision', resolution_id=row['resolution_id'],
                                     outcome='Reopened')
        self.assertEqual(reopened['history'][:-1], row['history'])
        self.assertEqual(reopened['assignment_history'], row['assignment_history'])
        self.assertEqual(reopened['assigned_team'], row['assigned_team'])
        self.assertEqual(reopened['status'], 'In review')
        self.assertEqual(reopened['version'], first['version'] + 1)
        self.assertEqual(self.review(self.review_payload(row)), reopened)
        later = self.staff_change(reopened, 'status', status='Resolved')
        self.assertTrue(later['can_request_review'])
        self.assertNotEqual(row['resolution_id'], later['resolution_id'])
        self.review(self.review_payload(later), 409)
        second = self.review(self.review_payload(later, 'b'))
        manual = self.staff_change(second, 'status', status='In review')
        self.assertFalse(manual['pending_review'])
        self.assertEqual(manual['version'], second['version'] + 1)
        self.assertEqual(manual['history'][:-1], second['history'])
        self.assertEqual(manual['review_history'][:-1], reopened['review_history'])
        for result in (manual, reopened):
            decision = result['review_history'][-1]
            self.assertEqual(decision['outcome'], 'Reopened')
            self.assertEqual(decision['decided_utc'], result['history'][-1]['created_utc'])
            self.assertEqual(decision['decision_note'], result['history'][-1]['note'])

    def test_queue_filters_and_assignment_conflicts(self):
        first = self.review(self.review_payload(self.resolved()))
        second = self.review(self.review_payload(self.resolved(assign=False), 'b'))
        self.submit()

        def queue(**params):
            return self.client.get('/api/demo/staff/complaints', headers=self.staff, params=params).json()

        self.assertEqual(queue()['total'], 3)
        self.assertEqual(queue(pending_only=True)['total'], 2)
        one = queue(pending_only=True, unassigned_only=True)
        self.assertEqual((one['pending_count'], one['total']), (2, 1))
        self.assertEqual(one['records'][0]['tracking_number'], second['tracking_number'])
        pages = [queue(pending_only=True, limit=1, offset=i)['records'][0] for i in range(2)]
        self.assertEqual({p['tracking_number'] for p in pages}, {r['tracking_number'] for r in (first, second)})
        changed = self.staff_change(first, 'assignment', assigned_team='General Services')
        self.assertTrue(changed['pending_review'])
        self.review(self.review_payload(changed, 'c'), 409)
        decision = dict(tracking_number=first['tracking_number'], resolution_id=first['resolution_id'],
                        expected_version=first['version'], outcome='Reopened', note='Fictional review reason.')
        url = '/api/demo/staff/review-decision'
        self.assertEqual(self.client.post(url, json=decision, headers=self.staff).status_code, 409)
        decision['expected_version'] = changed['version']
        for headers in (self.headers, dict(self.staff, **{'X-Demo-Staff-Key': 'wrong'})):
            self.assertEqual(self.client.post(url, json=decision, headers=headers).status_code, 403)
        for note in ('     ', 'a'*501, self.key):
            self.assertEqual(self.client.post(url, json=dict(decision, note=note), headers=self.staff).status_code, 422)
        self.assertEqual(self.tracked(first), changed)

    def test_failed_reopen_rolls_back_decision_and_version(self):
        import sqlite3
        pending = self.review(self.review_payload(self.resolved()))
        with sqlite3.connect(self.root/'demo-complaints.sqlite3') as db:
            db.execute("""CREATE TRIGGER simulated_failure BEFORE INSERT ON updates
                          BEGIN SELECT RAISE(ABORT, 'synthetic failure'); END""")
        db.close()
        # Exercise the transaction directly so the intentionally raised database
        # error never interrupts an HTTP response stream in the test transport.
        from fastapi import Request
        from resolveai.demo import ReviewDecision
        route = next(r for r in self.client.app.routes if r.path == '/api/demo/staff/review-decision')
        request = Request({'type': 'http', 'headers': [(k.lower().encode(), v.encode())
                                                       for k, v in self.staff.items()]})
        decision = ReviewDecision(tracking_number=pending['tracking_number'],
                                  resolution_id=pending['resolution_id'], outcome='Reopened',
                                  expected_version=pending['version'], note='Fictional review reason.')
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'synthetic failure'):
            route.endpoint(decision, request)
        self.assertEqual(self.tracked(pending), pending)

    def test_public_notes_reject_private_values_without_changing_pending_review(self):
        pending = self.review(self.review_payload(self.resolved()))
        for action, fields in [('status', {'status': 'In review'}),
                               ('assignment', {'assigned_team': None}),
                               ('review-decision', {'resolution_id': pending['resolution_id'],
                                                    'outcome': 'Not reopened'})]:
            for secret in (self.key, pending['tracking_number'].lower()):
                payload = dict(tracking_number=pending['tracking_number'], expected_version=pending['version'],
                               note='Fictional note ' + secret, **fields)
                response = self.client.post('/api/demo/staff/' + action, json=payload, headers=self.staff)
                self.assertEqual(response.status_code, 422)
                self.assertNotIn(secret, response.text)
        self.assertEqual(self.tracked(pending), pending)

    def test_retry_token_is_bound_to_one_complaint(self):
        first, second = self.resolved(), self.resolved()
        saved = self.review(self.review_payload(first))
        self.review(self.review_payload(second), 409)
        self.assertEqual(self.tracked(second), second)
        self.assertEqual(self.tracked(first), saved)

    def test_concurrent_decisions_have_one_winner(self):
        from concurrent.futures import ThreadPoolExecutor
        row = self.review(self.review_payload(self.resolved()))
        url = '/api/demo/staff/review-decision'
        body = dict(tracking_number=row['tracking_number'], resolution_id=row['resolution_id'],
                    expected_version=row['version'], note='Fictional public explanation.')

        def decide(outcome):
            return self.client.post(url, headers=self.staff, json=dict(body, outcome=outcome))

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(decide, ['Reopened', 'Not reopened']))
        self.assertEqual(sorted(r.status_code for r in results), [200, 409])
        saved = next(r.json() for r in results if r.status_code == 200)
        body['expected_version'] = saved['version']
        self.assertEqual(decide('Reopened').status_code, 409)
        self.assertEqual(saved['version'], row['version'] + 1)
        self.assertEqual(self.tracked(row), saved)
        self.assertFalse(saved['pending_review'])


if __name__ == '__main__':
    unittest.main()
