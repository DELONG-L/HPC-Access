# HPC-Access

A portable Codex skill for using Slurm or PBS HPC through your own SSH configuration. [中文说明](README.zh-CN.md)

The skill supports connection checks, project transfers, environment preparation, authorized job submission, monitoring, and result collection. Network access can use Tailscale, a school VPN, a permitted direct route, or an SSH jump host. A jump host with internal cluster access can remove the need for local VPN. The package contains no server addresses, account names, credentials, fixed partitions, or institution-specific QOS policies.

## Install

Repository access requires an authorized GitHub account.

Give Codex this request:

> Install the `hpc-access` skill from the `hpc-access/` directory of https://github.com/DELONG-L/HPC-Access. Read the current instructions first, inspect any existing skill with the same name, and preserve it unless I explicitly authorize replacement. After installation, report the installed location and how to refresh discovery in my current client. Do not connect to a server or submit jobs during installation.

Manual installation: clone this repository, then copy **only `hpc-access/`** into your Codex skills directory (usually `~/.codex/skills/`). If that folder already exists, compare the versions and choose how to keep or replace it before copying. This portable package must not silently overwrite an existing installation with local cluster settings.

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

For a PBS destination reached through a Tailscale jump host:

```bash
bash hpc-access/scripts/check_connection.sh \
  --ssh-alias research-pbs --network tailscale --scheduler pbs \
  --jump-alias research-jump --queue YOUR_QUEUE
```

The jump alias can be omitted when `ProxyJump` is already configured. The network mode describes the first hop. To check a VPN path, use a separate direct alias; a working jump route does not verify VPN status. See [connection setup](hpc-access/references/connection.md).

## Job templates

[slurm-job.sh](hpc-access/assets/slurm-job.sh) and [pbs-job.sh](hpc-access/assets/pbs-job.sh) deliberately stop until you add the project's environment and execution command. Each expects a fresh absolute `RUN_DIR`, records start/exit information, and refuses to overwrite an earlier run record. Request resources and log paths according to the cluster's actual policy; create the log directory before submitting.

Select the scheduler explicitly for PBS; existing Slurm helper calls remain compatible. PBS queue and resource policy are site-specific. There is no automatic fallback or experiment migration. It does not install cluster software, grant access, or submit work on its own.

## Validation

```bash
python3 -m unittest discover -s tests -v
bash -n hpc-access/scripts/check_connection.sh
bash -n hpc-access/assets/slurm-job.sh
bash -n hpc-access/assets/pbs-job.sh
```

Tests use local mock commands and temporary files. They check argument handling, network-mode selection, jump routing, scheduler selection, connection failure, and both template guards; they do not launch cluster jobs. Report live checks separately.

License: [MIT](LICENSE).
