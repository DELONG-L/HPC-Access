import json
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "hpc-access"


class Package(unittest.TestCase):
    def test_group_keys(self):
        config = SKILL / "config"
        resources = json.loads((config / "resources.json").read_text())
        names = [resources["hpc"]["host"]] + [n["host"] for n in resources["cetus"]["login_nodes"]]
        keys = (config / "known_hosts").read_text().splitlines()
        self.assertEqual([line.split()[0] for line in keys], names)
        self.assertEqual(len({line.split()[2] for line in keys}), len(keys))
        for key in keys:
            self.assertRegex(key, r"^\S+ ssh-ed25519 [a-zA-Z0-9+/=]+$")
            subprocess.run(["ssh-keygen", "-lf", "-"], input=key+"\n", text=True,
                           check=True, capture_output=True)

    def test_no_local_profiles_or_private_credentials(self):
        for path in SKILL.rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            self.assertNotIn(path.name, {"ssh.conf", "probe.conf", "profile.json", ".env"})
            self.assertNotRegex(path.name, r"^id_|[.](key|pem)$")
            self.assertNotRegex(path.read_text(), r"-----BEGIN [A-Z ]*PRIVATE KEY-----|"
                                r"github_pat_[a-zA-Z0-9_]{20,}|gh[pousr]_[a-zA-Z0-9]{30,}|"
                                r"tskey-[a-zA-Z0-9-]{20,}|/(Users|home)/[^/\s<>]+/")

    def test_references_are_packaged(self):
        for md in [*SKILL.rglob("*.md"), *ROOT.glob("README*.md")]:
            for target in re.findall(r"\]\(([^)]+)\)", md.read_text()):
                if target.startswith(("http", "#")):
                    continue
                dest = (md.parent / target.split("#")[0]).resolve()
                self.assertTrue(dest.exists(), dest)
                if SKILL in md.parents:
                    self.assertIn(SKILL, dest.parents)
