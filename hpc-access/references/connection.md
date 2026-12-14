# Group connection profiles

## Local setup

The default profile directory is `~/.ssh/hpc-access/`. Different clients running under the same OS account can reuse this profile. When upgrading an existing CETUS profile from v2.0–v2.2, run `python3 scripts/cluster.py configure` once with your usual profile directory. The command regenerates both managed SSH files using saved accounts, key paths and relay overrides. Review custom edits first. Pass `--directory PATH` before the subcommand for another isolated profile. Do not put a profile in the repository. Inspect only the fields needed for this task. If given an existing alias, use `ssh -G ALIAS` to identify the intended account and key path locally. Do not assume the workstation username is the cluster username. Do not print complete configs or copy keys.

Use only the options that apply. Replace uppercase examples. The SSH agent and default OpenSSH identities work without explicit key paths.

```bash
python3 scripts/cluster.py configure --hpc-user HPC_USER
python3 scripts/cluster.py configure --cetus-user CETUS_USER --cetus-key ~/.ssh/MY_CETUS_KEY
```

The second call keeps the HPC account. A CETUS-only profile tries direct access first and skips Linux before trying Raspberry Pi TCP and then Windows TCP. Use `--hpc-key PATH` for a nondefault HPC identity. If a shared device has a different Tailscale IPv4 address in the member's device list, use `--hpc-ip ADDRESS`, `--pi3-ip ADDRESS` or `--windows-ip ADDRESS` for that device only. These options preserve the original host identity. Existing profile data is local. Rerun `configure` with no arguments to refresh generated files if profile paths have changed. Store personal changes outside the generated files. No group profile is required for the custom workflow below.

## Routes and checks

| Path | Login01 | Login02 | Requirements |
| --- | --- | --- | --- |
| Campus or connected VPN | `cetus-direct` | `cetus-backup-direct` | CETUS identity, direct network access |
| Linux jump | `cetus` | `cetus-backup` | HPC and CETUS SSH identities, Tailscale |
| Raspberry Pi TCP | `cetus-pi3` | `cetus-pi3-backup` | CETUS identity, Tailscale access to UTS-pi3 |
| Windows TCP | `cetus-tcp` | `cetus-tcp-backup` | CETUS identity, Tailscale access to the relay |

```bash
python3 scripts/cluster.py snapshot hpc
python3 scripts/cluster.py check cetus
python3 scripts/cluster.py check cetus --route pi3
python3 scripts/cluster.py check cetus --node 2
python3 scripts/cluster.py check cetus --route tcp --node 2
python3 scripts/cluster.py job cetus 123.server
```

Try the rows in order, Login01 before Login02. Automatic direct checks use a 3-second SSH connection and handshake timeout per node. A CETUS probe can take up to 110 seconds overall per alias to allow for slow authentication and PBS queries. Stop if that limit expires. Never treat an ambiguous timeout as permission to try another route.

Use `--route direct|linux|pi3|tcp` to pin a path. With a pinned route the default node is login01. Use `--node 2` for login02. An explicit node alone allows automatic transport selection for that node. The automatic selector retries only recognized transport errors before successful login. Unknown failures stop. Do not downgrade a host-key error to a connectivity issue.

Checks use `probe.conf` with BatchMode on both SSH hops. A passphrase-protected identity needs the user's unlocked agent for noninteractive checks. If interactive login is required, the member can use their normal terminal with `ssh.conf`. Both TCP relays forward port 2221 to Login01 and port 2222 to Login02. Use your own CETUS identity. Access to each relay depends on its Tailscale permissions. Do not use a relay administrator account. On first configuration, the tool copies [the group host keys](../config/known_hosts) to the local profile. SSH uses the original destination’s HostKeyAlias. The tool checks the local copy against the package before probing and refuses to replace it if it changes. Confirm a changed key through a trusted administrator before updating the pins.

For subsequent operations, replace the example alias with the one returned by the successful check. Keep using the same profile even if an identically named alias exists in the personal config.

```bash
profile="$HOME/.ssh/hpc-access/ssh.conf"
ssh -F "$profile" cetus-pi3 hostname
scp -F "$profile" cetus-pi3:projects/PROJECT/metrics.json ./
rsync --dry-run -av -e "ssh -F \"$profile\"" ./src/ cetus-pi3:projects/PROJECT/src/
```

## Custom SSH aliases

Obtain the endpoint, port, username, network path, and host-key fingerprint from the cluster administrator. Keep personal settings outside this package.

Start from `../assets/ssh-config.example`. Replace the placeholders locally, choose a distinct alias, and preserve any existing entries. Use the same alias consistently for SSH and transfers. Private keys remain on the user's device; provide only the public key when the administrator asks for one.

Network modes:

- `tailscale`: use the user's installed and authorized Tailscale client; examine its state before SSH. Relay operation can still be usable.
- `vpn`: verify SSH through the user-managed school VPN. If the endpoint cannot be reached, ask the user to check or connect the VPN through its usual client.
- `direct`: use an administrator-approved campus or other direct network route. Do not try this as an automatic fallback from a failed VPN/Tailscale path.

For existing personal aliases, use `bash scripts/check_connection.sh --ssh-alias ALIAS --network MODE --scheduler slurm|pbs` from the skill directory, selecting one scheduler. The helper does not edit configuration, accept new host keys, bypass host-key checks, request passwords, install packages, or submit jobs. Unknown host keys and interactive-only authentication require the user's normal setup first. An SSH failure can reflect routing, authentication, a stale host key, or server availability; do not label every failure as a VPN problem.

Use the observed login identity to check the intended project directory and scheduler access separately. Avoid printing complete SSH configurations or private inventories into shared records.

### SSH jump hosts

When a permitted host can reach an internal cluster, configure `ProxyJump` in the destination alias. For example: local computer → Tailscale → jump host → internal cluster login node. Local VPN is unnecessary if this path works. Select Slurm or PBS from the final destination, even if the jump host itself runs a different scheduler.

The example config includes separate jump, destination, and direct aliases. Keep each private key locally and disable agent forwarding. Normal `ssh`, `scp`, and `rsync -e ssh` commands inherit the destination alias's jump route; no intermediate file copy on the jump host is needed.

```bash
bash hpc-access/scripts/check_connection.sh \
  --ssh-alias research-pbs --network tailscale --scheduler pbs \
  --jump-alias research-jump --queue YOUR_QUEUE
```

`--jump-alias` explicitly selects the jump with `ssh -J` and checks its SSH service first, without checking its scheduler. It can be omitted when the destination alias already defines `ProxyJump`. Configure noninteractive authentication, trusted host keys, and connection timeouts for the jump alias as well as the destination; destination SSH options are not all inherited by the jump process.

`--network` describes how the local computer reaches the first hop. It does not override SSH configuration or prove that a VPN tunnel is active. To verify a campus/VPN route, explicitly use a direct alias with `ProxyJump none` and no `ProxyCommand`, and inspect the VPN client separately when relevant. Do not use jump-route success as proof of local VPN connectivity.

Diagnose local network/jump SSH, jump-to-destination forwarding, destination authentication, and scheduler errors separately. Report route changes. An alternate login host may still depend on the same jump host. Do not automatically start VPN or migrate compute workloads when a route fails.

Once submitted, batch jobs remain managed by the destination scheduler after SSH disconnects. A broken submission response is ambiguous: check the scheduler for the intended run before resubmitting, to avoid duplicate jobs.
