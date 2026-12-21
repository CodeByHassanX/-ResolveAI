"""Host runner. Build test tables from metadata only, without running Alembic."""

import unittest

from test_table_permissions import ROOT, DisposablePostgres


class InactiveTeams(DisposablePostgres):
    def test_disposable_workflow(self):
        result = self.client(
            "python",
            "-m",
            "unittest",
            "-v",
            "team_lab.scenarios",
            mounts=("-v", f"{ROOT / 'team_lab'}:/work/team_lab:ro"),
        )
        self.assertIn("Ran 12 tests", result)
        print(result, flush=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
