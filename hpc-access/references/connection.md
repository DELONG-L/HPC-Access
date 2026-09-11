# Connection setup

Obtain the endpoint, port, username, network path, and host-key fingerprint from the cluster administrator. Keep these in personal configuration; do not add them to this package.

Start from `../assets/ssh-config.example`. Replace the placeholders locally, choose a distinct alias, and preserve any existing entries. Use the same alias consistently for SSH and transfers. Private keys remain on the user's device; provide only the public key when the administrator asks for one.

Network modes:

- `tailscale`: use the user's installed and authorized Tailscale client; examine its state before SSH. Relay operation can still be usable.
- `vpn`: verify SSH through the user-managed school VPN. If the endpoint cannot be reached, ask the user to check or connect the VPN through its usual client.
- `direct`: use an administrator-approved campus or other direct network route. Do not try this as an automatic fallback from a failed VPN/Tailscale path.

The helper does not edit configuration, accept new host keys, bypass host-key checks, request passwords, install packages, or submit jobs. Unknown host keys and interactive-only authentication require the user's normal setup first. An SSH failure can reflect routing, authentication, a stale host key, or server availability; do not label every failure as a VPN problem.

Use the observed login identity to check the intended project directory and scheduler access separately. Avoid printing complete SSH configurations or private inventories into shared records.

## SSH jump hosts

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
