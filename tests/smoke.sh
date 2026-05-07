#!/usr/bin/env bash
set -euo pipefail
bash -n build/build.sh
python3 -m py_compile scripts/social_guard.py
./scripts/social_guard.py <<<"Urgent: verify your account login here https://bad.tld"
