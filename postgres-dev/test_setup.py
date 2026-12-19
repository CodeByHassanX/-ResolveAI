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
        self.assertEqual(set(self.config["volumes"]), {"pgdata", "dev_secret", "admin_secret"})
        self.assertFalse(self.services["db"].get("ports"))
        tools = self.services["tools"]
        self.assertTrue(tools["read_only"])
        self.assertEqual(len(tools["volumes"]), 1)
        mount = tools["volumes"][0]
        self.assertEqual(mount["source"], "dev_secret")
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
        setup
        cmp -s /developer/original /developer/password
        mv /developer/password /developer/missing
        if setup 2>/dev/null; then exit 1; fi
        test ! -e /developer/password
        """
        # No Compose mounts, real passwords, or database processes in this test.
        docker("run", "--rm", "--network", "none", "--tmpfs", "/cluster",
               "--tmpfs", "/admin", "--tmpfs", "/developer",
               "--entrypoint", "/bin/sh", init["image"], "-c", script)


if __name__ == "__main__":
    unittest.main()
