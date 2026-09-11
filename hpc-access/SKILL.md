---
name: hpc-access
description: Connect to a configured Slurm or PBS HPC through a personal SSH alias, prepare file transfers and environments, submit authorized jobs, and inspect logs and results. Use for cluster access, SSH jump-host connections, and job operations; does not configure VPN credentials or migrate experiments automatically.
---

# HPC Access

Use the user's selected compute backend and scheduler. An SSH jump host is transport only; its scheduler does not determine the destination's scheduler. Connection details live in their personal SSH configuration or explicitly designated private project configuration. This package contains no production endpoints or credentials.

## Establish the target

- Identify the destination SSH alias, scheduler (`slurm` or `pbs`), optional jump alias, network mode (`tailscale`, `vpn`, or `direct`), project directory, and task scope. Read existing project instructions and sync rules first.
- Honor an explicit target. If an alias is missing or the selected path is unavailable, report that condition; do not substitute another host or scheduler.
- For Tailscale, inspect the existing network state. A Tailscale jump host with internal access to the destination can remove the need for local VPN; check that route before suggesting VPN. For an explicitly selected VPN route, have the user connect through their normal client if needed. Do not collect or automate VPN credentials.
- Use `scripts/check_connection.sh --ssh-alias ALIAS --network MODE --scheduler slurm|pbs` (optionally `--jump-alias JUMP` and PBS `--queue NAME`) for a lightweight read-only preflight. It checks destination SSH and the selected scheduler commands; Slurm is the compatibility default. An explicit jump alias gets an SSH-only check, independent of its scheduler. This checks command availability, not submission entitlement or GPU execution.
- If connection configuration is missing, read [connection.md](references/connection.md). Preserve existing SSH entries and verify the host key through the administrator's trusted channel.

## Prepare work

- Distinguish network reachability, login identity, filesystem access, job-submission permissions, and allocated compute. Report only what the check established.
- Inspect live partitions/queues, resource types, account/QOS or queue ACL access, time limits, and job state when they affect the request. Do not assume the hardware or policy from a template or another user.
- Keep source code and experimental provenance in the local project. Treat the HPC workspace as an execution copy unless the project explicitly uses a different arrangement.
- Before transfer, identify source and destination paths, expected files, exclusions, and return scope. Preview transfers when useful; never infer authorization for destination deletion from a sync request.
- Use a project-specific environment. Record dependency and code versions. Do not modify a shared environment without explicit authorization.

## Run and inspect

Read only the selected scheduler reference: [slurm-workflow.md](references/slurm-workflow.md) or [pbs-workflow.md](references/pbs-workflow.md). Adapt `assets/slurm-job.sh` or `assets/pbs-job.sh` to the verified target configuration. Never mix Slurm and PBS commands. The template deliberately exits until its run directory and execution entrypoint are configured.

- Honor previously authorized execution scope; do not add an approval loop for each ordinary step. A request to prepare or review a job does not authorize submitting it.
- Use the selected scheduler for GPU and long-running CPU work. Do not launch background training through SSH, `nohup`, `tmux`, or `screen` to avoid scheduler ownership.
- Use the GPU and other resources requested and allocated to the job. Extra device visibility is not permission to use extra devices.
- For a new environment or execution path, propose or run a bounded smoke check according to the user's authorized scope before expanding to the full workload.
- Capture job ID, code revision, configuration, input versions, environment, and output locations. A submitted job ID is not a completed experiment.
- Combine scheduler status, exit code, application logs, and expected outputs when reporting completion. Keep failed-run evidence and distinguish scientific validation from a runtime check.
- Cancel only the explicitly scoped job IDs after checking ownership. A failed run is not blanket authorization for unlimited retries or a larger resource request.
- Return the agreed files and verify the transfer. Preserve important data, checkpoints, and collaborators' work during cleanup; report retention locations and unresolved items.

## Scope

Supports Slurm and PBS Pro/OpenPBS-style commands, with direct or SSH jump-host transport. There is no automatic failover or workload migration. Server addresses, usernames, account names, partition/QOS choices, keys, and network policies are deployment-specific.
