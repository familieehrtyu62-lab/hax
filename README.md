# SentinelOS (Ubuntu LTS Privacy Distribution)

SentinelOS is a hardened Ubuntu LTS defensive distribution for high-risk journalists, NGOs, and human-rights organizations.

## Security baseline (defensive-only)
- Reproducible `live-build` ISO pipeline (UEFI/Secure Boot aware)
- Strict hardening: AppArmor + hardened sysctl + default-deny nftables + audit rules
- Minimal metadata: volatile journald + telemetry services masked
- Isolation-first workflow: VMs/containers + quarantine path for untrusted content
- Local-only AI risk scoring (no cloud dependency, no outbound telemetry)

## Build
```bash
./build/build.sh
```

## Validate
```bash
./tests/smoke.sh
```
