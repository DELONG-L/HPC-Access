# HPC Access

Use the group's Linux HPC (Slurm) and CETUS (PBS) with a local agent or directly from a terminal. Start with either account. [中文说明](README.zh-CN.md) · [Changes](CHANGELOG.md)

## Install

All clients use the same [SKILL.md](hpc-access/SKILL.md) and scripts. You need access to this private repository, Python 3.9+ and OpenSSH. Run on a workstation with cluster access. A cloud sandbox does not automatically share your local SSH identities or Tailscale connection.

If your agent can access private GitHub repositories and a local terminal, ask it:

> Install the hpc-access skill from https://github.com/DELONG-L/HPC-Access in this client's personal skills directory. Keep the entire hpc-access/ subdirectory intact. Stop if a skill with this name already exists. Do not connect to a cluster or submit jobs during installation.

Alternatively, replace `claude` in the last command with the appropriate option below. If you have a clone already, run just the last command from its root.

```bash
git clone https://github.com/DELONG-L/HPC-Access.git
cd HPC-Access
python3 install.py --agent claude
```

| Local client | Option | Install location |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `claude` | `~/.claude/skills/hpc-access/` |
| [Codex](https://developers.openai.com/api/reference/cli) | `codex` | `~/.agents/skills/hpc-access/` |
| [Cursor](https://cursor.com/docs/skills) | `cursor` | `~/.cursor/skills/hpc-access/` |
| [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/) | `gemini` | `~/.gemini/skills/hpc-access/` |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference) | `copilot` | `~/.copilot/skills/hpc-access/` |

Add `--dry-run` to preview the destination. Reload skills or start a new session after installation. Clients that read `~/.agents/skills/` can share a single `--agent shared` installation. Avoid duplicate copies. For other [Agent Skills](https://agentskills.io/specification) clients use `python3 install.py --skills-dir PATH` with the parent skills directory.

Without native skill discovery, point the agent to `hpc-access/SKILL.md` in the clone or use the CLI below. On Windows, substitute `py -3` for `python3` where needed. Job scripts run on the cluster using Bash.

**When upgrading to v2.3.0 from an earlier v2 release**, review existing customizations before replacing your skill directory. Run `python3 hpc-access/scripts/cluster.py configure` once with the new version to add the Pi aliases using your existing account and key settings. Different clients using the same OS account can then reuse that profile.

## First use

If you only have a Linux HPC account, start there. Replace the example username with yours.

> Use the HPC Access skill to configure my Linux HPC account HPC_USER and check my Slurm access. Do not submit a job.

When you get a CETUS account:

> Use the HPC Access skill to add my CETUS account CETUS_USER, keep my Linux HPC settings and check the cyber queue.

Use your existing local SSH identity. For a nondefault key, give your agent the file path only. Never send a private key, password or token. The generated profile stays under `~/.ssh/hpc-access/`. It leaves your main SSH config intact. Installation grants no cluster or network permissions.

## How CETUS connects

| Priority | Path | Login01 alias | Login02 alias |
| --- | --- | --- | --- |
| 1 | Campus or an already connected VPN | `cetus-direct` | `cetus-backup-direct` |
| 2 | Linux HPC over Tailscale | `cetus` | `cetus-backup` |
| 3 | Raspberry Pi (UTS-pi3) over Tailscale | `cetus-pi3` | `cetus-pi3-backup` |
| 4 | Windows TCP over Tailscale | `cetus-tcp` | `cetus-tcp-backup` |

Each path checks Login01 before Login02. Direct checks use the current network and never start a VPN. A CETUS-only profile skips Linux and tries the Pi before Windows. Each relay requires Tailscale access to that device. Neither requires a relay account or relay key. Every path authenticates to CETUS with your own credentials. Automatic selection uses read-only probes and stops on authentication, trust or scheduler errors. An explicit route stays fixed. No job is replayed or moved between clusters.

## Command line

From the repository root, use only commands for accounts you have. These checks need noninteractive SSH. Unlock your SSH agent first if required.

```bash
python3 hpc-access/scripts/cluster.py configure --hpc-user HPC_USER
python3 hpc-access/scripts/cluster.py snapshot hpc
python3 hpc-access/scripts/cluster.py configure --cetus-user CETUS_USER
python3 hpc-access/scripts/cluster.py check cetus
python3 hpc-access/scripts/cluster.py check cetus --route pi3
python3 hpc-access/scripts/cluster.py check cetus --node 2
python3 hpc-access/scripts/cluster.py check cetus --route tcp --node 2
```

After a successful check, use its `selected_alias` with the generated profile. For example, if the result is `cetus-pi3`, run `ssh -F ~/.ssh/hpc-access/ssh.conf cetus-pi3`. Run `configure` again without arguments after moving or updating the skill. The [connection guide](hpc-access/references/connection.md) covers custom keys, shared device addresses, transfers and the original `check_connection.sh` interface.

For compute, follow the [group job workflow](hpc-access/references/run-lifecycle.md). Verify live queue rules, submit only within the user's scope, and check results before cleanup. To run the local mock tests use `python3 -m unittest discover -s tests -v`.

This private package includes group endpoints and SSH server public keys. Keep local profiles outside Git and keep the group configuration private. [MIT license](LICENSE).
