#!/usr/bin/env python3
"""Local-only defensive social-engineering scoring."""
import json
import re
import sys
from urllib.parse import urlparse

BRAND_DOMAINS = {
    "microsoft.com", "google.com", "proton.me", "signal.org", "icloud.com", "github.com"
}

RISK_PATTERNS = {
    r"urgent|immediately|final warning|act now": 20,
    r"verify (your )?account|password expires|security alert": 20,
    r"gift card|crypto payment|wire transfer|bank transfer": 35,
    r"login here|sign in now|confirm your credentials": 20,
    r"confidential|do not tell anyone": 15,
}


def typosquat_risk(host: str) -> int:
    for brand in BRAND_DOMAINS:
        if host != brand and host.replace('-', '') == brand.replace('.', ''):
            return 25
        if brand in host and not host.endswith(brand):
            return 20
    return 0


def score(text: str) -> dict:
    score_val = 0
    reasons = []
    for pattern, weight in RISK_PATTERNS.items():
        if re.search(pattern, text, re.IGNORECASE):
            score_val += weight
            reasons.append(f"pattern:{pattern}")

    urls = re.findall(r"https?://[^\s)>'\"]+", text)
    if urls:
        score_val += 10
        reasons.append("contains_url")

    for u in urls:
        host = (urlparse(u).hostname or "").lower()
        t = typosquat_risk(host)
        if t:
            score_val += t
            reasons.append(f"typosquat:{host}")

    score_val = min(score_val, 100)
    level = "high" if score_val >= 60 else "medium" if score_val >= 30 else "low"
    return {"risk": score_val, "level": level, "reasons": reasons, "offline": True}


if __name__ == "__main__":
    body = sys.stdin.read()
    print(json.dumps(score(body)))
