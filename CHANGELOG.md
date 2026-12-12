# Changelog

## 2.0.0 · 2026-12-12

- Add separate Linux HPC and CETUS account settings, group host keys and isolated OpenSSH profiles.
- Prefer Linux HPC, then Windows TCP, then campus or an active VPN for automatic CETUS checks. Allow explicit paths and node selection.
- Add resource and individual job snapshots for both schedulers.
- Add group job templates with per-attempt submission receipts, manifest and result checks, and recovery guidance.
- Retain custom aliases, the original connection helper and generic job templates. The distribution now contains private group endpoints. Keep it within the authorized group.
