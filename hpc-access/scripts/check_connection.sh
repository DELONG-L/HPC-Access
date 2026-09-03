#!/usr/bin/env bash
set -euo pipefail
usage(){ printf '%s\n' 'Usage: check_connection.sh --ssh-alias ALIAS --network tailscale|vpn|direct'; }
ssh_alias=''; network=''
while (($#)); do
  case "$1" in
    --ssh-alias|--network)
      (($# >= 2)) || { usage >&2; exit 2; }
      if [[ "$1" == '--ssh-alias' ]]; then ssh_alias="$2"; else network="$2"; fi
      shift 2 ;;
    --help|-h) usage; exit 0 ;;
    *) usage >&2; exit 2 ;;
  esac
done
[[ "$ssh_alias" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || { echo 'Provide a personal SSH alias without spaces or options.' >&2; exit 2; }
case "$network" in tailscale|vpn|direct) ;; *) usage >&2; exit 2 ;; esac
command -v ssh >/dev/null || { echo 'SSH is unavailable.' >&2; exit 3; }
if [[ "$network" == tailscale ]]; then
  command -v tailscale >/dev/null || { echo 'Tailscale CLI is unavailable; check your installed client.' >&2; exit 3; }
  tailscale status >/dev/null || { echo 'Check your Tailscale connection.' >&2; exit 3; }
fi
if ssh -T -o BatchMode=yes -o ConnectTimeout=8 -o ConnectionAttempts=1 -o StrictHostKeyChecking=yes "$ssh_alias" 'command -v sbatch >/dev/null && command -v squeue >/dev/null'; then
  printf '%s\n' 'SSH and Slurm commands are available. Compute entitlement and GPU execution were not tested.'
else
  printf '%s\n' 'Connection or Slurm-command check failed. Check the selected network, SSH identity, host key, and cluster setup; no fallback was attempted.' >&2
  exit 4
fi
