import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class MultiClient(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))

    def execute(self, script, *args, ok=True):
        r = subprocess.run([sys.executable, script, *args], env=self.env, cwd=self.home,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode == 0, ok, r)
        return r

    def install(self, *args, **kwargs):
        return self.execute(ROOT / "install.py", *args, **kwargs)

    def test_agent_locations_and_no_overwrite(self):
        for agent, folder in (("claude", ".claude"), ("cursor", ".cursor"),
                              ("gemini", ".gemini"), ("copilot", ".copilot"),
                              ("codex", ".agents")):
            with self.subTest(agent=agent):
                skill = self.home / folder / "skills/hpc-access"
                self.install("--agent", agent, "--dry-run")
                self.assertFalse(skill.exists())
                self.install("--agent", agent)
                for asset in ("SKILL.md", "scripts/cluster.py", "config/resources.json",
                              "config/known_hosts", "references/connection.md", "assets/cetus.pbs.in"):
                    self.assertEqual((skill / asset).read_bytes(), (ROOT / "hpc-access" / asset).read_bytes())
                (skill / "SKILL.md").write_text("custom")
                self.install("--agent", agent, ok=False)
                self.assertEqual((skill / "SKILL.md").read_text(), "custom")
        self.assertFalse((self.home / ".ssh").exists())

    def test_legacy_codex_protected(self):
        (self.home / ".codex/skills/hpc-access").mkdir(parents=True)
        self.install("--agent", "codex", ok=False)
        self.assertFalse((self.home / ".agents/skills/hpc-access").exists())

    def test_shared_profile_survives_move(self):
        directory = self.home / "Other Agent"
        self.install("--skills-dir", directory)
        first = directory / "hpc-access"
        self.execute(first / "scripts/cluster.py", "configure", "--hpc-user", "alice")
        profile = self.home / ".ssh/hpc-access"
        original = (profile / "probe.conf").read_bytes()
        self.assertNotIn(str(directory).encode(), original)
        first.rename(directory / "inactive")
        self.install("--agent", "shared")
        cli = self.home / ".agents/skills/hpc-access/scripts/cluster.py"
        self.execute(cli, "configure")
        self.assertEqual(original, (profile / "probe.conf").read_bytes())
        self.execute(cli, "configure", "--cetus-user", "student")
        self.assertIn("ProxyJump hpc", (profile / "ssh.conf").read_text())
        (profile / "known_hosts").write_text("changed")
        self.execute(cli, "configure", ok=False)
        result = self.execute(cli, "check", "cetus", ok=False)
        self.assertIn("Host keys differ", result.stderr)
        self.assertEqual((profile / "known_hosts").read_text(), "changed")
