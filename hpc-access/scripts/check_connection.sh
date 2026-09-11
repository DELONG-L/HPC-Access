#!/usr/bin/env bash
set -euo pipefail
usage(){ printf '%s\n' 'Usage: check_connection.sh --ssh-alias ALIAS --network tailscale|vpn|direct [--scheduler slurm|pbs] [--jump-alias ALIAS] [--queue NAME]'; }
ssh_alias=''; network=''; scheduler=slurm; jump_alias=''; queue=''
valid_name(){ [[ "$1" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]]; }
while (($#)); do
  case "$1" in
    --ssh-alias|--network|--scheduler|--jump-alias|--queue)
      (($# >= 2)) && [[ -n "$2" ]] || { usage >&2; exit 2; }
      case "$1" in
        --ssh-alias) ssh_alias="$2" ;;
        --network) network="$2" ;;
        --scheduler) scheduler="$2" ;;
        --jump-alias) jump_alias="$2" ;;
        --queue) queue="$2" ;;
      esac
      shift 2 ;;
    --help|-h) usage; exit 0 ;;
    *) usage >&2; exit 2 ;;
  esac
done
valid_name "$ssh_alias" || { echo 'Provide a personal SSH alias without spaces or options.' >&2; exit 2; }
[[ -z "$jump_alias" ]] || valid_name "$jump_alias" || { usage >&2; exit 2; }
[[ -z "$queue" ]] || valid_name "$queue" || { usage >&2; exit 2; }
case "$network" in tailscale|vpn|direct) ;; *) usage >&2; exit 2 ;; esac
case "$scheduler" in slurm|pbs) ;; *) usage >&2; exit 2 ;; esac
[[ -z "$queue" || "$scheduler" == pbs ]] || { echo '--queue is a PBS check option.' >&2; exit 2; }
[[ -z "$jump_alias" || "$jump_alias" != "$ssh_alias" ]] || { echo 'The jump and destination aliases must differ.' >&2; exit 2; }
command -v ssh >/dev/null || { echo 'SSH is unavailable.' >&2; exit 3; }
if [[ "$network" == tailscale ]]; then
  command -v tailscale >/dev/null || { echo 'Tailscale CLI is unavailable; check your installed client.' >&2; exit 3; }
  tailscale status >/dev/null || { echo 'Check your Tailscale connection.' >&2; exit 3; }
fi
ssh_options=(-T -o BatchMode=yes -o ConnectTimeout=8 -o ConnectionAttempts=1 -o StrictHostKeyChecking=yes -o ForwardAgent=no)
if [[ -n "$jump_alias" ]]; then
  if ! ssh "${ssh_options[@]}" "$jump_alias" true; then
    echo 'Jump-host SSH failed; destination scheduler was not checked. No fallback was attempted.' >&2
    exit 4
  fi
  ssh_options+=(-J "$jump_alias")
fi
if [[ "$scheduler" == slurm ]]; then
  remote_check='command -v sbatch >/dev/null && command -v squeue >/dev/null'
else
  remote_check='command -v qsub >/dev/null && command -v qstat >/dev/null'
  # queue is restricted to plain names above, including when embedded in the remote command.
  if [[ -n "$queue" ]]; then remote_check+=" && qstat -Q '$queue'"; fi
fi
if ssh "${ssh_options[@]}" "$ssh_alias" "$remote_check"; then
  printf 'SSH and %s commands are available. Compute entitlement and GPU execution were not tested.\n' "$scheduler"
else
  printf '%s\n' 'Connection or scheduler-command check failed. Check the selected route, forwarding, SSH identity, host key, and scheduler/queue setup; no fallback was attempted.' >&2
  exit 4
fi
