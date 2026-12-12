import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "hpc-access"
CLI = SKILL / "scripts/cluster.py"


class Group(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.config = self.root / "profile with spaces"
        self.log = self.root / "calls"
        self.env = dict(os.environ, HOME=str(self.root), CALLS=str(self.log),
                        PATH=str(self.root) + os.pathsep + os.environ["PATH"])
        self.stub("ssh", r"""
echo "$5" >> "$CALLS"
case "$MODE" in
  failover) case "$5" in cetus-tcp) exit 0;; esac;;
  auth) echo 'Permission denied' >&2; exit 255;;
  trust) echo 'Host key verification failed. Connection timed out' >&2; exit 255;;
  pbs) echo host; exit 1;;
  direct) case "$5" in cetus-direct) exit 0;; esac;;
  *) exit 0;;
esac
echo 'Connection timed out' >&2
exit 255
""")

    def stub(self, name, body):
        f = self.root / name
        f.write_text("#!/bin/bash\n" + body + "\n")
        f.chmod(0o700)

    def invoke(self, *args, ok=True, mode=""):
        r = subprocess.run([sys.executable, CLI, "--directory", self.config, *args],
                           env=dict(self.env, MODE=mode), capture_output=True, text=True)
        self.assertEqual(r.returncode == 0, ok, r)
        return r.stdout

    def setup_both(self):
        self.invoke("configure", "--hpc-user", "alice", "--cetus-user", "student")

    def test_incremental_accounts(self):
        self.invoke("configure", "--hpc-user", "alice")
        self.invoke("check", "cetus", ok=False)
        self.assertFalse(self.log.exists())
        self.invoke("snapshot", "hpc")
        self.invoke("configure", "--cetus-user", "student")
        self.invoke("check", "cetus")
        self.assertEqual(self.log.read_text().splitlines(), ["hpc", "cetus"])
        self.assertFalse((self.root / ".ssh/config").exists())

    def test_cetus_only_and_shared_ip(self):
        self.invoke("configure", "--cetus-user", "student", "--windows-ip", "100.73.40.52")
        self.assertIn("selected_alias=cetus-tcp", self.invoke("check", "cetus"))
        text = (self.config / "ssh.conf").read_text()
        self.assertIn("HostName 100.73.40.52", text)
        self.assertNotIn("ProxyJump hpc", text)
        self.invoke("check", "cetus", "--route", "linux", ok=False)
        self.assertEqual(self.log.read_text().strip(), "cetus-tcp")

    def test_auto_order(self):
        self.setup_both()
        self.invoke("check", "cetus", mode="direct")
        self.assertEqual(self.log.read_text().splitlines(),
                         ["cetus", "cetus-backup", "cetus-tcp", "cetus-tcp-backup", "cetus-direct"])

    def test_network_fallback(self):
        self.setup_both()
        self.assertIn("selected_alias=cetus-tcp", self.invoke("snapshot", "cetus", mode="failover"))

    def test_explicit_target(self):
        self.setup_both()
        self.invoke("check", "cetus", "--route", "linux", ok=False, mode="failover")
        self.invoke("job", "cetus", "45.server", "--route", "tcp", "--node", "2")
        self.assertEqual(self.log.read_text().splitlines(), ["cetus", "cetus-tcp-backup"])

    def test_auth_trust_and_queue_errors_stop(self):
        self.setup_both()
        for mode in ("auth", "trust", "pbs"):
            self.invoke("check", "cetus", mode=mode, ok=False)
        self.assertEqual(self.log.read_text().splitlines(), ["cetus"] * 3)

    def test_reject_unsafe_values_and_stale_config(self):
        self.setup_both()
        self.invoke("configure", "--hpc-user", "test\nProxyCommand bad", ok=False)
        self.invoke("configure", "--windows-ip", "127.0.0.1", ok=False)
        self.invoke("job", "cetus", "1; id", ok=False)
        self.invoke("job", "hpc", "1.server", ok=False)
        (self.config / "probe.conf").write_text("Host *\n")
        self.invoke("check", "cetus", ok=False)
        self.invoke("configure", ok=False)
        self.assertFalse(self.log.exists())

    @unittest.skipUnless(shutil.which("ssh"), "OpenSSH client required")
    def test_effective_config(self):
        self.setup_both()
        known = SKILL / "config/known_hosts"
        records = known.read_text().splitlines()
        self.assertEqual(len(records), 3)
        for alias, jump, port, index in [
                ("hpc", None, 22, 0), ("cetus", "hpc", 22, 1),
                ("cetus-backup", "hpc", 22, 2), ("cetus-tcp", None, 2221, 1),
                ("cetus-tcp-backup", None, 2222, 2), ("cetus-direct", None, 22, 1),
                ("cetus-backup-direct", None, 22, 2)]:
            out = subprocess.check_output(["ssh", "-G", "-F", self.config / "probe.conf", alias],
                                          text=True, stdin=subprocess.DEVNULL, stderr=subprocess.PIPE)
            cfg = dict(i.split(" ", 1) for i in out.splitlines() if " " in i)
            self.assertEqual(cfg.get("proxyjump", "none"), jump or "none")
            self.assertEqual(cfg["user"], "student" if index else "alice")
            self.assertEqual(cfg["port"], str(port))
            self.assertEqual(cfg["hostkeyalias"], records[index].split()[0])
            self.assertEqual(cfg["userknownhostsfile"], str((self.config / "known_hosts").resolve()))
            self.assertIn(cfg["stricthostkeychecking"], ("yes", "true"))
            self.assertIn(cfg["batchmode"], ("yes", "true"))
