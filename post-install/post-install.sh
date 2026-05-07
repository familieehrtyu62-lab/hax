#!/usr/bin/env bash
set -euo pipefail

sudo apt-get update
sudo apt-get install -y --no-install-recommends cryptsetup-initramfs apparmor-profiles apparmor-profiles-extra

# journald metadata minimization
sudo sed -i 's/^#\?Storage=.*/Storage=volatile/' /etc/systemd/journald.conf
sudo sed -i 's/^#\?Compress=.*/Compress=yes/' /etc/systemd/journald.conf
sudo sed -i 's/^#\?ForwardToSyslog=.*/ForwardToSyslog=no/' /etc/systemd/journald.conf
sudo sed -i 's/^#\?MaxRetentionSec=.*/MaxRetentionSec=1day/' /etc/systemd/journald.conf

# boot hardening (grub)
sudo sed -i 's/^GRUB_CMDLINE_LINUX=.*/GRUB_CMDLINE_LINUX="slab_nomerge init_on_alloc=1 init_on_free=1 page_alloc.shuffle=1 pti=on randomize_kstack_offset=on vsyscall=none"/' /etc/default/grub
sudo update-grub

sudo systemctl enable nftables apparmor auditd usbguard
sudo systemctl restart systemd-journald

echo "SentinelOS post-install hardening applied"
