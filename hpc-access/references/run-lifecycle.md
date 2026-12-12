# Group job lifecycle

## Plan and reuse

Match the code snapshot, local changes, environment lock or package versions, immutable model and dataset revisions, hashes, configuration and seed. Reuse a verified deployment when these still match. Transfer only changed inputs. Separate source, caches and each run's outputs. Never reuse another member's credentials or alter shared environments.

Inspect live limits and project access. Use `sinfo`, `squeue` and permitted Slurm association or QOS checks for HPC. Use `qstat -Qf cyber` for CETUS, and check write permission separately. Free filesystem space does not imply quota. Queue counts do not determine idle GPUs. Estimate requested resources from comparable runs with headroom. For a new path start with a bounded test within the authorized budget.

## Render a group job

Start from [hpc.slurm.in](../assets/hpc.slurm.in) or [cetus.pbs.in](../assets/cetus.pbs.in). Copy and render locally. Both assume a verified Conda installation. Adapt the environment block to the actual deployment. Use the generic guarded templates for other sites.

- Set an absolute project path and create a new `runs/EXP_ID` directory exclusively. Use a distinct safe run label for each attempt under the same scientific experiment. Create logs and results before submission. Keep the plan version, inputs, environment, parameters, seed and parent checkpoint in the project record.
- Fill all double-brace fields. Use reviewed shell commands for the workload and stages. Keep secrets out of scripts and logs. Set `CODE_REVISION` to the deployed revision or snapshot. Use a modest verified resource request, including CPU, GPU, memory, time and any required QOS. Verify HPC account and partition, and confirm the selected CETUS queue before use.
- Set `EXPECTED_RESULTS` to one or more newline-separated literal, nonempty file paths relative to the new run's results directory. No absolute paths, parent traversal, symlinks, globs, blank lines or here-document delimiter. Validate important content and completeness separately.
- On HPC write to `$RUN_DIR/results/`. On CETUS, stage-in starts in the project. Run and stage-out start in a unique node-local scratch directory. In `staged` mode write to `$SCRATCH_DIR/results/`, then copy with e.g. `cp -a "$SCRATCH_DIR/results/." "$RUN_DIR/results/"`. The wrapper compares every declared copy with its source. In `direct` mode write directly to `$RUN_DIR/results/`. Use `:` only for intentionally empty stages. Save checkpoints to persistent storage during execution.
- Check rendered directives, run `bash -n`, inspect the actual paths and verify that the application respects the GPU allocation. Run project-specific validation inside stage-out before returning success if recovery requires retaining scratch.

## Submit and recover

For an authorized group submission, stage [submit_once.sh](../scripts/submit_once.sh) and the reviewed script in the same run directory. From the project root on the selected login node set `run` to its absolute path. Execute exactly the matching command.

```bash
bash "$run/submit_once.sh" hpc "$run" "$run/submit.slurm"
bash "$run/submit_once.sh" cetus "$run" "$run/submit.pbs"
```

The helper reserves `.submission` atomically per directory, records the script digest and keeps the raw response and confirmed job ID. Use the job ID without the optional Slurm cluster suffix for local Slurm queries. Keep the full PBS server suffix. If the response is missing or ambiguous, compare the receipt, job name, submit time, scheduler history and logs before considering another attempt. Never remove the reservation to force a retry. It cannot prevent a separate submission in another directory.

For a matrix, classify each planned configuration and seed. Skip verified completions, leave queued and running jobs alone, and repair incomplete transfers first. Retry a confirmed technical failure only within scope and budget. Resume with matching code, inputs, environment, optimizer state, progress and RNG state. Preserve earlier attempts. Never silently change precision, batch size, controls or seeds.

After completion compare scheduler state, stage exit codes, manifest, checksum list and scientific outputs. A missing exit record is inconclusive. On stage-out failure report host and scratch path immediately. Scheduler cleanup can remove scratch even when the wrapper retains it. Retrieve verified results promptly.
