"""Check Compose isolation and credential startup with disposable in-memory files."""
import json
from pathlib import Path
import subprocess
import unittest


def docker(*args):
    return subprocess.check_output(
        ["docker", *args], cwd=Path(__file__).resolve().parent, text=True
    )


class DevelopmentSetup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads(docker("compose", "--profile", "tools", "config", "--format", "json"))
        cls.services = cls.config["services"]

    def test_isolation(self):
        self.assertEqual(self.config["name"], "resolveai-pgdev")
        self.assertTrue(self.config["networks"]["default"]["internal"])
        self.assertEqual(set(self.config["volumes"]), {
            "pgdata", "dev_secret", "admin_secret", "app_secret", "migrator_secret"
        })
        self.assertFalse(self.services["db"].get("ports"))
        for service, secret in (("tools", "dev"), ("appcheck", "app"), ("migrator", "migrator")):
            client = self.services[service]
            self.assertTrue(client["read_only"])
            mount, = client["volumes"]
            self.assertEqual(mount["source"], secret + "_secret")
            account = "developer" if service == "tools" else secret
            self.assertEqual(mount["target"], "/" + account)
            self.assertEqual(client["command"], ["python", "check.py", account])
            self.assertTrue(mount["read_only"])

    def test_credential_lifecycle(self):
        init = self.services["credentials"]
        # Compose can retain escaped dollars in its serialized configuration.
        command = init["command"][0].replace("$$", "$")
        script = """
        set -eu
        setup() (
        """ + command + """
        )
        setup
        test "$(stat -c %a /admin/password)" = 400
        test "$(stat -c %a /developer/password)" = 440
        test "$(stat -c %g /developer/password)" = 10001
        if cmp -s /admin/password /developer/password; then exit 1; fi
        cp /developer/password /developer/original
        touch /cluster/PG_VERSION
        # Simulate a cluster created before the two new accounts existed.
        mv /admin/roles-ready /admin/old-marker
        mv /app/password /app/old
        mv /migrator/password /migrator/old
        setup
        test "$(stat -c %a /app/password)" = 440
        test "$(stat -c %a /migrator/password)" = 440
        if cmp -s /app/password /migrator/password; then exit 1; fi
        cp /app/password /app/original
        setup
        cmp -s /app/original /app/password
        cmp -s /developer/original /developer/password
        for dir in /admin /developer /app /migrator; do
            mv "$dir/password" "$dir/missing"
            if setup 2>/dev/null; then exit 1; fi
            test ! -e "$dir/password"
            mv "$dir/missing" "$dir/password"
        done
        cp /migrator/password /app/password
        if setup 2>/dev/null; then exit 1; fi
        head -c 65 /dev/zero > /app/password
        if setup 2>/dev/null; then exit 1; fi
        """
        # No Compose mounts, real passwords, or database processes in this test.
        docker("run", "--rm", "--network", "none", "--tmpfs", "/cluster",
               "--tmpfs", "/admin", "--tmpfs", "/developer",
               "--tmpfs", "/app", "--tmpfs", "/migrator",
               "--entrypoint", "/bin/sh", init["image"], "-c", script)


if __name__ == "__main__":
    unittest.main()
