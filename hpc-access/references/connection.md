# Connection setup

Obtain the endpoint, port, username, network path, and host-key fingerprint from the cluster administrator. Keep these in personal configuration; do not add them to this package.

Start from `../assets/ssh-config.example`. Replace the placeholders locally, choose a distinct alias, and preserve any existing entries. Use the same alias consistently for SSH and transfers. Private keys remain on the user's device; provide only the public key when the administrator asks for one.

Network modes:

- `tailscale`: use the user's installed and authorized Tailscale client; examine its state before SSH. Relay operation can still be usable.
- `vpn`: verify SSH through the user-managed school VPN. If the endpoint cannot be reached, ask the user to check or connect the VPN through its usual client.
- `direct`: use an administrator-approved campus or other direct network route. Do not try this as an automatic fallback from a failed VPN/Tailscale path.

The helper does not edit configuration, accept new host keys, bypass host-key checks, request passwords, install packages, or submit jobs. Unknown host keys and interactive-only authentication require the user's normal setup first. An SSH failure can reflect routing, authentication, a stale host key, or server availability; do not label every failure as a VPN problem.

Use the observed login identity to check the intended project directory and scheduler access separately. Avoid printing complete SSH configurations or private inventories into shared records.
