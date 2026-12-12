# HPC Access

Use the group's Linux HPC with Slurm and CETUS with PBS from Codex. Start with either account and add the other later. [中文说明](README.zh-CN.md) · [Changes](CHANGELOG.md)

## Install

You need access to this private repository. Ask Codex:

> Install the hpc-access skill from the hpc-access/ directory of https://github.com/DELONG-L/HPC-Access. Preserve any existing installation unless I approve replacement. Do not connect to a cluster or submit a job during installation.

For manual installation, copy the entire `hpc-access/` directory into your skills directory, usually `~/.codex/skills/`. Keep the bundled config and scripts together. The group tools use Python 3.9+ and OpenSSH. Job helpers use Bash on the cluster. Other skills are optional.

## First use

If you only have a Linux HPC account, start there. Replace the example username with yours.

> Use $hpc-access to configure my Linux HPC account HPC_USER and check my Slurm access. Do not submit a job.

When you get a CETUS account:

> Use $hpc-access to add my CETUS account CETUS_USER, keep my Linux HPC settings and check the cyber queue.

Use your existing local SSH identity. For a nondefault key, give Codex the file path only. Never send a private key, password or token. The generated profile stays under `~/.ssh/hpc-access/`. It leaves your main SSH config intact. Installation grants no cluster or network permissions.

## How CETUS connects

| Priority | Path | Login01 alias | Login02 alias |
| --- | --- | --- | --- |
| 1 | Linux HPC over Tailscale | `cetus` | `cetus-backup` |
| 2 | Windows TCP over Tailscale | `cetus-tcp` | `cetus-tcp-backup` |
| 3 | Campus or an already connected VPN | `cetus-direct` | `cetus-backup-direct` |

Each path checks the primary login node first. A CETUS-only profile starts with Windows TCP, which needs no Windows account or relay key. Every path authenticates to CETUS with your own credentials. Automatic selection uses read-only probes and stops on authentication, trust or scheduler errors. An explicit route stays fixed. No job is replayed or moved between clusters.

## Command line

From the repository root, use only commands for accounts you have. These checks need noninteractive SSH. Unlock your SSH agent first if required.

```bash
python3 hpc-access/scripts/cluster.py configure --hpc-user HPC_USER
python3 hpc-access/scripts/cluster.py snapshot hpc
python3 hpc-access/scripts/cluster.py configure --cetus-user CETUS_USER
python3 hpc-access/scripts/cluster.py check cetus
python3 hpc-access/scripts/cluster.py check cetus --route tcp --node 2
```

After a successful check, use its `selected_alias` with the generated profile. For example, if the result is `cetus-tcp`, run `ssh -F ~/.ssh/hpc-access/ssh.conf cetus-tcp`. Run `configure` again without arguments after moving or updating the skill. The [connection guide](hpc-access/references/connection.md) covers custom keys, shared device addresses, transfers and the original `check_connection.sh` interface.

For compute, follow the [group job workflow](hpc-access/references/run-lifecycle.md). Verify live queue rules, submit only within the user's scope, and check results before cleanup. To run the local mock tests use `python3 -m unittest discover -s tests -v`.

This private package includes group endpoints and SSH server public keys. Keep local profiles outside Git and keep the group configuration private. [MIT license](LICENSE).
