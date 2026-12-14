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
alias="${@: -2:1}"
echo "$alias" >> "$CALLS"
echo "$*" >> "$CALLS.args"
case "$MODE" in
  pi3) [[ "$alias" == cetus-pi3 ]] && exit 0;;
  pi3auth) if [[ "$alias" == cetus-pi3 ]]; then echo 'Permission denied (publickey)' >&2; exit 255; fi;;
  failover) case "$alias" in cetus-tcp) exit 0;; esac;;
  offline) echo 'ssh: connect to host node port 22: Operation timed out' >&2; exit 255;;
  slow) echo 'Connection to host port 22 timed out' >&2; exit 255;;
  linux) [[ "$alias" == cetus ]] && exit 0; echo 'No route to host' >&2; exit 255;;
  reset) [[ "$alias" == cetus-backup-direct ]] && exit 0; echo 'kex_exchange_identification: read: Connection reset by peer' >&2; exit 255;;
  auth) echo 'Permission denied' >&2; exit 255;;
  trust) echo 'Host key verification failed. Connection timed out' >&2; exit 255;;
  pbs) echo host; exit 1;;
  direct) case "$alias" in cetus-direct) exit 0;; esac;;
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
        self.assertEqual(self.log.read_text().splitlines(), ["hpc", "cetus-direct"])
        self.assertFalse((self.root / ".ssh/config").exists())

    def test_cetus_only_and_shared_ip(self):
        self.invoke("configure", "--cetus-user", "student", "--windows-ip", "100.73.40.52")
        self.assertIn("selected_alias=cetus-tcp", self.invoke("check", "cetus", mode="failover"))
        text = (self.config / "ssh.conf").read_text()
        self.assertIn("HostName 100.73.40.52", text)
        self.assertNotIn("ProxyJump hpc", text)
        self.invoke("check", "cetus", "--route", "linux", ok=False)
        self.assertEqual(self.log.read_text().splitlines(),
                         ["cetus-direct", "cetus-backup-direct",
                          "cetus-pi3", "cetus-pi3-backup", "cetus-tcp"])

    def test_pi_before_windows(self):
        self.setup_both()
        out = self.invoke("snapshot", "cetus", mode="pi3")
        self.assertIn("selected_alias=cetus-pi3", out)
        self.assertEqual(self.log.read_text().splitlines(),
                         ["cetus-direct", "cetus-backup-direct", "cetus", "cetus-backup", "cetus-pi3"])

    def test_cetus_only_pi_shared_address(self):
        self.invoke("configure", "--cetus-user", "student", "--pi3-ip", "100.71.72.73")
        self.invoke("configure")
        self.invoke("check", "cetus", "--route", "pi3")
        self.invoke("job", "cetus", "42.server", "--route", "pi3", "--node", "2")
        self.assertEqual(self.log.read_text().splitlines(), ["cetus-pi3", "cetus-pi3-backup"])
        config = (self.config / "probe.conf").read_text()
        self.assertEqual(config.count("HostName 100.71.72.73"), 2)
        self.assertEqual(config.count("HostName 100.113.119.23"), 2)
        self.assertNotIn("ProxyJump hpc", config)
        self.invoke("configure", "--pi3-ip", "192.168.1.1", ok=False)
        self.assertEqual(config, (self.config / "probe.conf").read_text())

    def test_pi_auth_stops(self):
        self.setup_both()
        self.invoke("check", "cetus", ok=False, mode="pi3auth")
        self.assertEqual(self.log.read_text().splitlines()[-1], "cetus-pi3")

    def test_refresh_legacy_profile(self):
        self.invoke("configure", "--cetus-user", "student", "--windows-ip", "100.73.40.52")
        files = ("profile.json", "known_hosts")
        old = [(self.config / name).read_bytes() for name in files]
        for name in ("probe.conf", "ssh.conf"):
            path = self.config / name
            text = path.read_text()
            path.write_text(text[:text.index("Host cetus-pi3")] + text[text.index("Host *") :])
        self.invoke("check", "cetus", ok=False)
        self.assertFalse(self.log.exists())
        self.invoke("configure")
        self.assertEqual(old, [(self.config / name).read_bytes() for name in files])
        for name in ("probe.conf", "ssh.conf"):
            text = (self.config / name).read_text()
            self.assertIn("Host cetus-pi3-backup", text)
            self.assertIn("HostName 100.73.40.52", text)
        self.invoke("check", "cetus", "--route", "pi3")

    def test_auto_order(self):
        self.setup_both()
        self.invoke("check", "cetus", mode="direct")
        self.assertEqual(self.log.read_text().splitlines(),
                         ["cetus-direct"])
        self.assertIn("-oConnectTimeout=3", Path(str(self.log) + ".args").read_text())

    def test_all_paths_offline(self):
        self.setup_both()
        self.invoke("check", "cetus", ok=False, mode="offline")
        self.assertEqual(self.log.read_text().splitlines(),
                         ["cetus-direct", "cetus-backup-direct", "cetus", "cetus-backup",
                          "cetus-pi3", "cetus-pi3-backup", "cetus-tcp", "cetus-tcp-backup"])

    def test_direct_backup_after_early_reset(self):
        self.setup_both()
        self.invoke("check", "cetus", mode="reset")
        self.assertEqual(self.log.read_text().splitlines(), ["cetus-direct", "cetus-backup-direct"])

    def test_node_filter(self):
        self.setup_both()
        self.invoke("job", "cetus", "45.server", "--node", "2", ok=False, mode="offline")
        self.assertEqual(self.log.read_text().splitlines(),
                         ["cetus-backup-direct", "cetus-backup", "cetus-pi3-backup", "cetus-tcp-backup"])

    def test_linux_before_tcp(self):
        self.setup_both()
        self.invoke("snapshot", "cetus", mode="linux")
        self.assertEqual(self.log.read_text().splitlines(),
                         ["cetus-direct", "cetus-backup-direct", "cetus"])

    def test_pinned_direct(self):
        self.setup_both()
        self.invoke("check", "cetus", "--route", "direct", mode="offline", ok=False)
        self.assertNotIn("-oConnectTimeout=3", Path(str(self.log) + ".args").read_text())
        self.assertEqual(self.log.read_text().splitlines(), ["cetus-direct"])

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
        for mode in ("auth", "trust", "pbs", "slow"):
            self.invoke("check", "cetus", mode=mode, ok=False)
        self.assertEqual(self.log.read_text().splitlines(), ["cetus-direct"] * 4)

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
                ("cetus-backup-direct", None, 22, 2), ("cetus-pi3", None, 2221, 1),
                ("cetus-pi3-backup", None, 2222, 2)]:
            out = subprocess.check_output(["ssh", "-G", "-F", self.config / "probe.conf", alias],
                                          text=True, stdin=subprocess.DEVNULL, stderr=subprocess.PIPE)
            cfg = dict(i.split(" ", 1) for i in out.splitlines() if " " in i)
            self.assertEqual(cfg.get("proxyjump", "none"), jump or "none")
            if alias.startswith("cetus-pi3"):
                self.assertEqual(cfg["hostname"], "100.99.116.118")
            if alias.startswith("cetus-tcp"):
                self.assertEqual(cfg["hostname"], "100.113.119.23")
            self.assertIn(cfg["forwardagent"], ("no", "false"))
            self.assertEqual(cfg["user"], "student" if index else "alice")
            self.assertEqual(cfg["port"], str(port))
            self.assertEqual(cfg["hostkeyalias"], records[index].split()[0])
            self.assertEqual(cfg["userknownhostsfile"], str((self.config / "known_hosts").resolve()))
            self.assertIn(cfg["stricthostkeychecking"], ("yes", "true"))
            self.assertIn(cfg["batchmode"], ("yes", "true"))
