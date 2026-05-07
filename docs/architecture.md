# SentinelOS Architecture (Hardened v2)

## Threat model
Primary threats: phishing, credential theft, document malware, ISP/network surveillance, endpoint compromise via userland exploits, and metadata leakage.

## Security domains
- `dom0-host`: minimal trusted control plane
- `net-vm`: VPN/Tor egress gateway
- `work-vm`: daily reporting and writing
- `comms-vm`: email/chat compartment
- `docs-vm`: disposable document analysis

## Enforcement layers
1. Secure boot chain + signed artifacts
2. Kernel/sysctl hardening and hardened boot params
3. Mandatory access control with AppArmor profiles
4. nftables default deny (ingress/egress)
5. Service minimization + systemd restrictions
6. Quarantine + offline static scanning for untrusted files
7. Local-only social-engineering and typosquat detection

## Network privacy
- DNS via dnscrypt-proxy
- Tor optional forced routing profile
- VPN-first boot profile supported
- Per-domain egress segmentation via libvirt virtual networks

## Recovery
- Encrypted external backups
- Signed recovery media
- Integrity monitoring with AIDE + audit rules
