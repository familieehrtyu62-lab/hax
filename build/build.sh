#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_DIR="${ROOT_DIR}/out"
BUILD_DIR="${ROOT_DIR}/.build/live-build"
PROFILE="sentinelos"
VERSION="$(date -u +%Y.%m.%d)"

export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-1735689600}"
export LC_ALL=C.UTF-8
export LANG=C.UTF-8

mkdir -p "${OUT_DIR}" "${BUILD_DIR}"

command -v lb >/dev/null || { echo "live-build is required"; exit 1; }
command -v gpg >/dev/null || { echo "gpg is required"; exit 1; }

echo "[+] Cleaning previous build"
rm -rf "${BUILD_DIR:?}"/*

cp -a "${ROOT_DIR}/manifests" "${BUILD_DIR}/"
cp -a "${ROOT_DIR}/chroot" "${BUILD_DIR}/"
cp -a "${ROOT_DIR}/config" "${BUILD_DIR}/"
cp -a "${ROOT_DIR}/branding" "${BUILD_DIR}/"
cp -a "${ROOT_DIR}/scripts" "${BUILD_DIR}/"

pushd "${BUILD_DIR}" >/dev/null

lb config \
  --architectures amd64 \
  --distribution noble \
  --archive-areas "main universe" \
  --debian-installer live \
  --bootappend-live "boot=live components apparmor=1 security=apparmor" \
  --iso-application "SentinelOS" \
  --iso-preparer "SentinelOS Build System" \
  --iso-publisher "SentinelOS Project" \
  --iso-volume "SENTINELOS_${VERSION}" \
  --uefi-secure-boot auto \
  --apt-indices false

mkdir -p config/package-lists config/includes.chroot/etc/sentinel
cp manifests/base.list.chroot config/package-lists/
cp manifests/remove.list.chroot config/package-lists/
cp -a config/* config/includes.chroot/etc/sentinel/
cp -a scripts config/includes.chroot/etc/sentinel/
cp -a chroot/hooks/* config/hooks/live/

lb build

ISO_PATH="$(find . -maxdepth 1 -name '*.iso' | head -n1)"
if [[ -z "${ISO_PATH}" ]]; then
  echo "[-] ISO build failed"
  exit 1
fi

cp "${ISO_PATH}" "${OUT_DIR}/sentinelos-${VERSION}.iso"
sha256sum "${OUT_DIR}/sentinelos-${VERSION}.iso" > "${OUT_DIR}/sentinelos-${VERSION}.iso.sha256"

if [[ -f "${ROOT_DIR}/build/signing.key" ]]; then
  gpg --batch --yes --pinentry-mode loopback --detach-sign \
    -u "$(gpg --list-keys --with-colons | awk -F: '/^pub/{print $5; exit}')" \
    "${OUT_DIR}/sentinelos-${VERSION}.iso"
fi

popd >/dev/null

echo "[+] Done: ${OUT_DIR}/sentinelos-${VERSION}.iso"
