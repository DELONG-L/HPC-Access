# HPC-Access

A portable Codex skill for using a Slurm HPC through your own SSH configuration. [中文说明](README.zh-CN.md)

The skill supports connection checks, project transfers, environment preparation, authorized job submission, monitoring, and result collection. Network access can use Tailscale, a school VPN, or a permitted direct route. The package contains no server addresses, account names, credentials, fixed partitions, or institution-specific QOS policies.

## Install

Give Codex this request:

> Install the `hpc-access` skill from the `hpc-access/` directory of https://github.com/DELONG-L/HPC-Access. Read the current instructions first, inspect any existing skill with the same name, and preserve it unless I explicitly authorize replacement. After installation, report the installed location and how to refresh discovery in my current client. Do not connect to a server or submit jobs during installation.

Manual installation: clone this repository, then copy **only `hpc-access/`** into your Codex skills directory (usually `~/.codex/skills/`). If that folder already exists, compare the versions and choose how to keep or replace it before copying. This public package must not silently overwrite a private, multi-cluster variant.

## Configure and use

1. Obtain your network access, endpoint, personal username, and host-key fingerprint from the administrator.
2. Configure your personal SSH alias using [ssh-config.example](hpc-access/assets/ssh-config.example). Store the filled configuration locally, outside this repository.
3. Complete normal network and SSH setup; then ask Codex to use `$hpc-access` with the alias, network mode, project directory, and intended task.

Example:

> Use $hpc-access to check my `research-hpc` alias through my school VPN and prepare a small Slurm job for the current project. Inspect current resource policy, show the transfer plan and script, and do not submit yet.

The read-only helper can also be run directly:

```bash
bash hpc-access/scripts/check_connection.sh --ssh-alias research-hpc --network vpn
```

Use `tailscale` or `direct` only when that is your selected network path. The helper requires existing noninteractive SSH access and a trusted host key. It does not log in to VPNs or change configuration. Successful preflight does not establish compute entitlement or validate a GPU workload.

## Job template

[slurm-job.sh](hpc-access/assets/slurm-job.sh) deliberately stops until you add the project's environment and execution command. It expects a fresh absolute `RUN_DIR`, records start/exit information, and refuses to overwrite an earlier run record. Request resources and log paths according to the cluster's actual policy; create the log directory before submitting.

The first release supports Slurm only. It includes no PBS/CETUS backend, automatic fallback, or experiment migration. It does not install cluster software, grant access, or submit work on its own.

## Validation

```bash
python3 -m unittest discover -s tests -v
bash -n hpc-access/scripts/check_connection.sh
bash -n hpc-access/assets/slurm-job.sh
```

Tests use local mock commands and temporary files. They check argument handling, network-mode selection, connection failure, and template guards; they do not launch cluster jobs. Report live checks separately.

License: [MIT](LICENSE).
