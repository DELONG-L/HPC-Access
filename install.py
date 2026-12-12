#!/usr/bin/env python3
"""Install a local copy of HPC Access without connecting to any service."""
import argparse
import os
from pathlib import Path
import shutil
import tempfile

SOURCE = Path(__file__).resolve().parent / "hpc-access"
ROOTS = {
    "codex": ".agents/skills",
    "claude": ".claude/skills",
    "cursor": ".cursor/skills",
    "gemini": ".gemini/skills",
    "copilot": ".copilot/skills",
    "shared": ".agents/skills",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--agent", choices=ROOTS)
    target.add_argument("--skills-dir", type=Path, help="Parent directory for hpc-access/")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    root = args.skills_dir.expanduser() if args.skills_dir else Path.home() / ROOTS[args.agent]
    root = root.resolve()
    dest = root / SOURCE.name
    if SOURCE == root or SOURCE in root.parents:
        parser.error("Choose a location outside the source skill")
    candidates = [dest]
    if args.agent in ("codex", "shared"):
        candidates.append(Path.home() / ".codex/skills/hpc-access")
    if args.agent in ("gemini", "cursor", "copilot"):
        candidates.append(Path.home() / ".agents/skills/hpc-access")
    for candidate in candidates:
        if os.path.lexists(candidate):
            parser.error(f"Existing installation at {candidate}. Review it before installing another copy.")
    print(f"Destination: {dest}")
    if args.dry_run:
        return
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        stage = Path(tmp) / SOURCE.name
        shutil.copytree(SOURCE, stage, ignore=shutil.ignore_patterns(
            "__pycache__", "*.pyc", ".DS_Store", "profile.json", "probe.conf", "ssh.conf"))
        if os.path.lexists(dest):
            parser.error("The destination appeared during installation. No changes made to it.")
        stage.rename(dest)
    print("Installed. Reload skills or start a new agent session.")


if __name__ == "__main__":
    main()
