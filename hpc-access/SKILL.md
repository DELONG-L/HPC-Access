---
name: hpc-access
description: Use the group's Linux HPC (Slurm) and CETUS (PBS) for connection and resource checks, file transfers, authorized job submission, monitoring, recovery and results. Supports campus or VPN, Linux SSH jumps, Raspberry Pi and Windows TCP forwarding, and existing personal Slurm or PBS aliases.
---

# HPC Access

## Execution environment

Resolve paths relative to the directory containing this file. Use the local terminal available to your client. The group tools require Python 3.9+ and OpenSSH. Use `python` or `py -3` where appropriate. No vendor-specific API, slash command or other skill is required. Keep client-specific metadata optional.

Run connection checks on the member's authorized workstation with its SSH identities and network access. If the client has no local terminal or runs in a separate cloud sandbox, provide the equivalent local commands and distinguish instructions from verified results. Never move private keys into an agent environment.

## Select a destination

Respect the user's target and scope. Login, resource discovery and job submission are separate actions. Read project instructions before syncing data or running work. Never turn an installation, planning or status request into a submission.

- Linux HPC uses Slurm. Members can start with just their HPC account.
- CETUS uses PBS. A Linux HPC account alone cannot log in to CETUS. Use the member's CETUS credentials on every path.
- A jump host only carries traffic. Never move jobs between clusters when transport fails. For an unspecified platform compare memory needs, data location, queue constraints and reproducibility. Check the relevant accounts only.
- For a personal alias or a different cluster, preserve the original [custom SSH workflow](references/connection.md#custom-ssh-aliases).

## Connect with the group profile

Run from this skill's directory. Read [connection.md](references/connection.md) on first use, when accounts change, for explicit routes or when a connection fails. Inspect existing settings first. Use the member's specified username and local identity path when known. Ask only for missing account information. Never request passwords, tokens or private key contents. Do not change global SSH settings.

1. For authorized setup, run `python3 scripts/cluster.py configure` with just the accounts available. Later add a second account without replacing the first. When upgrading an existing CETUS profile to v2.3, run `python3 scripts/cluster.py configure` once without account arguments to refresh both SSH files. Preserve custom profiles and key pins. Neither TCP relay requires a relay login.
2. Choose one read-only operation. Use `check hpc` or `check cetus` for access, `snapshot hpc` or `snapshot cetus` for resources, and `job BACKEND JOB_ID` for a specific job. Pass these arguments to `python3 scripts/cluster.py`. A snapshot is sufficient as a connection check.
3. For CETUS, try the current campus or connected VPN path first, then Linux HPC if configured, then UTS-pi3 TCP, then Windows TCP. Try login01 before login02 on each path. Use `--route pi3` for the Pi and `--route tcp` for Windows. Explicit routes stay fixed. Use `--node 2` only when Login02 is requested. Stop on authentication, identity, access policy, configuration or scheduler errors. Never start a VPN or change host trust automatically.
4. Report the successful `selected_alias` and use it with the generated `ssh.conf` for subsequent SSH and transfers. Never redirect existing work to another cluster, repeat a submission on a second route or assume a disconnected job failed.

## Run and recover

Read [Slurm](references/slurm-workflow.md) or [PBS](references/pbs-workflow.md) according to the destination. Consult [run lifecycle](references/run-lifecycle.md) before staging, submitting or resuming a group run. The group defaults in [resources.json](config/resources.json) are planning hints. Check live queue access, allocation, storage and actual site policy.

- Keep source and experiment records in the local project. Preview transfer scope. Exclude credentials, environments, caches and unrelated outputs. Never use deletion flags without explicit scope.
- Use the scheduler for GPU and long-running compute. Keep application usage within the allocation. Do not run training on a login host or evade scheduling with background processes.
- Preserve the authorized budget and scope. Reuse matching deployments and immutable inputs. Reconcile earlier attempts before submitting. Capture the full scheduler ID and evidence paths.
- Confirm ownership and current state before an authorized cancellation, then verify the result. Check scheduler status, logs, exit codes and required artifacts independently before claiming completion. Retain failed-run evidence.
