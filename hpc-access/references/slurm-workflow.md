# Slurm execution and records

## Before submission

Read the project's experiment protocol and existing execution notes. Determine a job's input, output, code revision, environment, expected duration, and acceptance checks. Inspect current partitions and constraints with `sinfo` and relevant `scontrol` queries; query account/QOS associations only when permitted. Visible resources may not be available to the current account.

Choose a verified partition, optional account/QOS, CPU count, host memory, time limit, and GPU request appropriate to this installation. GPU request syntax and type labels vary; do not add unverified GPU types or fixed limits to the template.

For the group template use [run lifecycle](run-lifecycle.md). For a custom cluster copy `assets/slurm-job.sh` into the project's run directory. Configure the environment and entrypoint, set the output directory, and create the log directory before `sbatch` (Slurm opens logs before executing the script). Use a fresh run directory for a new attempt. Set `--output` and `--error` explicitly and record the final submission command.

The template's `RUN_DIR` must already be an absolute existing directory. It refuses to reuse a directory with a run record. The script records process exit and runtime context; the project supplies any scientific result checks.

## Observe the job

- `sbatch`: submit the reviewed script; preserve the returned job identifier.
- `squeue -u "$USER"`: inspect the current user's queued/running jobs and pending reason.
- `scontrol show job JOB_ID`: inspect a specific verified job ID.
- `sacct -j JOB_ID --format=JobID,State,ExitCode,Elapsed,AllocTRES`: inspect available accounting, including failed or completed jobs. Accounting can be disabled or delayed.
- `scancel JOB_ID`: cancel the specifically authorized job after checking identity and ownership.

Replace `JOB_ID` with the intended numeric identifier. Never cancel all users' work or automatically repeat submissions because a job is queued. Compare scheduler state with logs, exit information, and expected output files. A completed shell script can still produce incomplete or invalid scientific output.

## Transfer and preserve evidence

Confirm source/destination paths and use the project's declared exclusions. Keep data, model caches, environment directories, credentials, and large checkpoints outside routine code sync unless explicitly needed. `rsync --dry-run --itemize-changes` can preview a planned transfer; do not add deletion flags merely to make two directories identical.

Record backend/alias, scheduler, job ID, source revision, uncommitted-change snapshot when relevant, configuration and data versions, environment, start/end time, logs, and output location. Keep original failed runs when retrying with changes. Return the agreed metrics, manifests, and logs first; transfer large artifacts according to project retention needs.

Official references: [Slurm overview](https://slurm.schedmd.com/quickstart.html), [sbatch](https://slurm.schedmd.com/sbatch.html), [squeue](https://slurm.schedmd.com/squeue.html), [sacct](https://slurm.schedmd.com/sacct.html).
