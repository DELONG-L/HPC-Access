# Changelog

## 2.2.0 · 2026-12-14

- Check CETUS directly on campus or through an active VPN before trying Linux HPC and then Windows TCP. CETUS-only profiles skip Linux.
- Preserve v2.1.0 SSH profiles, pinned routes and node selection. No reconfiguration is required.
- Shorten automatic direct connection attempts and allow more time for slow CETUS authentication and PBS queries.

## 2.1.0 · 2026-12-12

- Install one Agent Skills package for multiple local clients with a dry run and protection against overwriting existing skills.
- Reuse the same per-user SSH profile across installations. Refresh v2.0.0 profiles once with `configure`. A changed host key requires independent verification.
- Document use from a terminal and clients without automatic skill discovery.

## 2.0.0 · 2026-12-12

- Add separate Linux HPC and CETUS account settings, group host keys and isolated OpenSSH profiles.
- Prefer Linux HPC, then Windows TCP, then campus or an active VPN for automatic CETUS checks. Allow explicit paths and node selection.
- Add resource and individual job snapshots for both schedulers.
- Add group job templates with per-attempt submission receipts, manifest and result checks, and recovery guidance.
- Retain custom aliases, the original connection helper and generic job templates. The distribution now contains private group endpoints. Keep it within the authorized group.
