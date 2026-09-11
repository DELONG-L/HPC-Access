#!/usr/bin/env bash
# Template: set resources on the qsub command using verified cluster policy.
# Create a fresh absolute RUN_DIR and its log directory before submission.
# Configure environment/entrypoint in this copy; no workload runs by default.
set -euo pipefail
: "${PBS_JOBID:?Run through PBS after reviewing the resource request}"
: "${RUN_DIR:?Set an absolute existing output directory}"
[[ "$RUN_DIR" == /* && -d "$RUN_DIR" ]] || { echo 'RUN_DIR must be an absolute existing directory.' >&2; exit 2; }
# Avoid overwriting records from an earlier attempt.
( set -o noclobber; : > "$RUN_DIR/run-start.txt" ) 2>/dev/null || { echo 'This run directory already has a record.' >&2; exit 2; }
{
  printf 'scheduler=pbs\n'
  printf 'pbs_gpufile=%s\n' "${PBS_GPUFILE:-unset}"
  printf 'job_id=%s\n' "$PBS_JOBID"
  printf 'started_utc=%s\n' "$(date -u +%FT%TZ)"
  printf 'working_directory=%s\n' "$PWD"
  printf 'cuda_visible_devices=%s\n' "${CUDA_VISIBLE_DEVICES:-unset}"
  printf 'code_revision=%s\n' "${CODE_REVISION:-not-recorded}"
} > "$RUN_DIR/run-start.txt"
trap 'result=$?; printf "exit_code=%s\nfinished_utc=%s\n" "$result" "$(date -u +%FT%TZ)" > "$RUN_DIR/run-exit.txt"; exit "$result"' EXIT
# Replace the following guard with the project's environment activation and command.
echo 'Configure this template with the project environment and execution command before submission.' >&2
exit 2
