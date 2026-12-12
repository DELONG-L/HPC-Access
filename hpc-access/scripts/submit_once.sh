#!/bin/bash
# Run on the selected login node, after validation, from the intended working directory.
# Usage: bash submit_once.sh hpc|cetus /absolute/run/dir submit-file
set -euo pipefail
[[ $# == 3 ]] || exit 2
backend=$1
run=$2
script=$3
[[ "$run" == /* && "$run" != / && -d "$run" && -f "$script" ]] || exit 2
[[ "$(realpath "$script")" == "$(realpath "$run")/"* && "$script" != -* && "$(realpath "$run")" != / ]] || exit 2
case "$backend" in
  hpc) command=(sbatch --parsable); directive='#SBATCH'; pattern='^[0-9]+(;[A-Za-z0-9._-]+)?$' ;;
  cetus) command=(qsub); directive='#PBS'; pattern='^[0-9]+(\[[0-9,:%-]*\])?([.][A-Za-z0-9_.-]+)?$' ;;
  *) exit 2 ;;
esac
command -v "${command[0]}" >/dev/null
grep -q "^$directive " "$script" || exit 2
case "$backend" in
  cetus) grep -Eq '^#PBS[[:space:]]+-q[[:space:]]+cyber[[:space:]]*$' "$script" || exit 2 ;;
esac
if [[ -e "$run/run-start.txt" ]] || compgen -G "$run/run-*.manifest" >/dev/null; then
  echo "Existing run record. Reconcile before any retry." >&2
  exit 3
fi
if grep -Eq '[{][{][A-Z_0-9]+[}][}]' "$script"; then echo "Unrendered job" >&2; exit 2; fi
bash -n "$script"
mkdir -p "$run/logs" "$run/results"
receipt="$run/.submission"
if ! mkdir -m 700 "$receipt"; then
  echo "STOP: cannot reserve $receipt. Reconcile job state before any retry." >&2
  if [[ -s "$receipt/job_id" ]]; then cat "$receipt/job_id" >&2; fi
  exit 3
fi
{
  printf 'backend=%s\nsubmitted_from=%s\nattempted_at=%s\n' "$backend" "$PWD" "$(date -u +%FT%TZ)"
  sha256sum "$script"
} > "$receipt/request"
# Keep the reservation even on scheduler rejection, terminal loss or ambiguous output.
if "${command[@]}" "$script" > "$receipt/response"; then
  id=$(cat "$receipt/response")
  if [[ "$id" =~ $pattern ]]; then
    printf '%s\n' "$id" > "$receipt/id.tmp"
    mv "$receipt/id.tmp" "$receipt/job_id"
    printf '%s\n' "$id"
    exit 0
  fi
fi
echo "No confirmed job ID. Inspect scheduler and $receipt/response. Do not replay." >&2
exit 4
