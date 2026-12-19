"""Generate local aggregate analysis and exploratory baseline evaluation."""
import json
from pathlib import Path
from resolveai.core import Snapshot, evaluate_baselines


def main():
    root = Path(__file__).resolve().parents[2]
    snapshot = Snapshot(root / 'data/extracts/nyc311_dot_pothole_2025_01')
    output = root / 'artifacts'
    output.mkdir(exist_ok=True)
    report = {'summary': snapshot.summary(), 'baseline_evaluation': evaluate_baselines(snapshot)}
    (output / 'analysis.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
