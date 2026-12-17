"""Snapshot validation and transparent descriptive analysis; no repair inference."""
import hashlib
import json
import statistics
from collections import Counter
from datetime import datetime
from pathlib import Path

FIELDS = ('unique_key', 'created_date', 'closed_date', 'agency', 'complaint_type', 'descriptor', 'status', 'resolution_description')


def timestamp(value):
    if not value:
        return None
    try:
        result = datetime.fromisoformat(value)
        return result if result.tzinfo is None else None
    except (ValueError, TypeError):
        return None


def flags(row):
    issues = []
    created, closed = timestamp(row.get('created_date')), timestamp(row.get('closed_date'))
    if not created:
        issues.append('invalid_creation')
    if row.get('closed_date') and not closed:
        issues.append('invalid_closure')
    if row.get('status') == 'Closed' and not closed:
        issues.append('closed_without_valid_date')
    if row.get('status') != 'Closed' and row.get('closed_date'):
        issues.append('nonclosed_with_closure_date')
    if created and closed and closed < created:
        issues.append('closure_before_creation')
    if not row.get('status'):
        issues.append('missing_status')
    return issues


def interval_hours(row):
    """Calendar-hour proxy, eligible only for recorded Closed rows with valid dates."""
    if row.get('status') != 'Closed' or flags(row):
        return None
    created, closed = timestamp(row.get('created_date')), timestamp(row.get('closed_date'))
    return (closed - created).total_seconds() / 3600 if created and closed else None


class Snapshot:
    def __init__(self, directory):
        directory = Path(directory)
        raw = (directory / 'records.json').read_bytes()
        self.provenance = json.loads((directory / 'provenance.json').read_text(encoding='utf-8-sig'))
        if hashlib.sha256(raw).hexdigest().upper() != self.provenance['sha256_saved_json'].upper():
            raise ValueError('Snapshot checksum mismatch. Investigate before using this data.')
        self.rows = json.loads(raw)
        if not isinstance(self.rows, list) or not self.rows:
            raise ValueError('Expected a nonempty JSON record array.')
        self.by_id = {}
        for row in self.rows:
            key = row.get('unique_key')
            if not key or key in self.by_id:
                raise ValueError('Missing or repeated request ID.')
            if (row.get('agency'), row.get('complaint_type'), row.get('descriptor')) != ('DOT', 'Street Condition', 'Pothole'):
                raise ValueError('Snapshot contains a different cohort.')
            created = timestamp(row.get('created_date'))
            if not created or not datetime(2025, 1, 1) <= created < datetime(2025, 2, 1):
                raise ValueError('Snapshot creation date outside January 2025.')
            self.by_id[key] = row
        if len(self.rows) != self.provenance['row_count']:
            raise ValueError('Snapshot count does not match provenance.')

    def select(self, status='', query='', flagged=False):
        query = query.casefold()
        return [row for row in self.rows if
                (not status or row.get('status') == status) and
                (not flagged or flags(row)) and
                (not query or query in ' '.join(str(row.get(k, '')) for k in FIELDS).casefold())]

    def summary(self):
        durations = [v for row in self.rows if (v := interval_hours(row)) is not None]
        issues = Counter(issue for row in self.rows for issue in flags(row))
        descriptions = Counter(row.get('resolution_description', '<missing>') for row in self.rows)
        return {
            'records': len(self.rows),
            'status_counts': dict(Counter(row.get('status', '<missing>') for row in self.rows)),
            'daily_counts': dict(sorted(Counter(row['created_date'][:10] for row in self.rows).items())),
            'missing_fields': {k: sum(not row.get(k) for row in self.rows) for k in FIELDS},
            'flags': dict(issues), 'flagged_records': sum(bool(flags(row)) for row in self.rows),
            'eligible_closed_records': len(durations),
            'excluded_from_duration': len(self.rows) - len(durations),
            'calendar_hours': {'median': statistics.median(durations) if durations else None,
                               'mean': statistics.mean(durations) if durations else None,
                               'min': min(durations) if durations else None,
                               'max': max(durations) if durations else None},
            'common_agency_descriptions': [{'description': k, 'count': v} for k, v in descriptions.most_common(5)],
            'retrieved_at_utc': self.provenance['retrieved_at_utc'],
            'limitations': 'One winter-month snapshot; calendar-hour proxies, not verified repair times or SLA results. Flags require interpretation, not automatic correction.'
        }


def evaluate_baselines(snapshot):
    """Retrospective research only; labels known by Jan 22 train cutoff."""
    cutoff = datetime(2025, 1, 22)
    eligible = [r for r in snapshot.rows if interval_hours(r) is not None]
    train = [r for r in eligible if timestamp(r['created_date']) < cutoff and timestamp(r['closed_date']) < cutoff]
    test = [r for r in eligible if timestamp(r['created_date']) >= cutoff]
    if not train or not test:
        return {'status': 'insufficient eligible train/test records'}
    median = statistics.median(interval_hours(r) for r in train)
    weekday = {day: statistics.median(interval_hours(r) for r in train if timestamp(r['created_date']).weekday() == day)
               for day in range(7) if any(timestamp(r['created_date']).weekday() == day for r in train)}
    errors = lambda predicted: statistics.mean(abs(interval_hours(r) - predicted(r)) for r in test)
    return {
        'status': 'exploratory retrospective comparison; not deployed',
        'train_cutoff_source_calendar': cutoff.isoformat(), 'train_records': len(train), 'test_records': len(test),
        'other_closed_records_excluded': len(eligible) - len(train) - len(test),
        'training_median_hours': median,
        'test_mae_hours_global_median': errors(lambda r: median),
        'test_mae_hours_weekday_median': errors(lambda r: weekday.get(timestamp(r['created_date']).weekday(), median)),
        'limitations': 'Train labels restricted to closures before cutoff. Test only observed eligible Closed cases. Selection bias, unconfirmed time conventions, one month and no independent repair labels prevent operational claims. No tuning or test-based deployment choice.'
    }
