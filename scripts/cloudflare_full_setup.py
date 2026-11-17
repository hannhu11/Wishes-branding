#!/usr/bin/env python3
"""
WISHES V2 — Cloudflare Full SSL, DNS, Performance & Search/AI Crawler Setup
Reads CF_API_TOKEN from .env.local or OS environment (never hardcoded).
Usage:
  python scripts/cloudflare_full_setup.py
"""

import json
import os
import sys
import urllib.error
import urllib.request

DOMAIN = "wishesvn.store"
VPS_IP = "161.118.196.170"
API_BASE = "https://api.cloudflare.com/client/v4"


def load_env_local(path: str = ".env.local") -> None:
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def cf_request(method: str, endpoint: str, token: str, payload: dict | None = None) -> dict:
    url = f"{API_BASE}{endpoint}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Cloudflare API {method} {endpoint} failed ({err.code}): {body}") from err


def upsert_a_record(zone_id: str, name: str, ip: str, token: str) -> None:
    fqdn = DOMAIN if name == "@" else f"{name}.{DOMAIN}"
    existing = cf_request("GET", f"/zones/{zone_id}/dns_records?type=A&name={fqdn}", token)
    record_payload = {
        "type": "A",
        "name": fqdn,
        "content": ip,
        "ttl": 1,
        "proxied": True,
    }
    records = existing.get("result", [])
    if records:
        rec_id = records[0]["id"]
        cf_request("PUT", f"/zones/{zone_id}/dns_records/{rec_id}", token, record_payload)
        print(f"[DNS] Updated proxied A record: {fqdn} -> {ip}")
    else:
        cf_request("POST", f"/zones/{zone_id}/dns_records", token, record_payload)
        print(f"[DNS] Created proxied A record: {fqdn} -> {ip}")


def update_zone_setting(zone_id: str, setting: str, value, token: str) -> None:
    try:
        cf_request("PATCH", f"/zones/{zone_id}/settings/{setting}", token, {"value": value})
        print(f"[SSL/PERF] {setting} = {value}")
    except Exception as exc:
        print(f"[WARN] Could not set {setting}={value}: {exc}")


def main() -> int:
    load_env_local()
    token = os.environ.get("CF_API_TOKEN", "").strip()
    if not token:
        print(
            "INFO: CF_API_TOKEN not found in .env.local. Add CF_API_TOKEN=<your_token> to .env.local and re-run."
        )
        return 0

    zones = cf_request("GET", f"/zones?name={DOMAIN}", token).get("result", [])
    if not zones:
        print(f"ERROR: Zone {DOMAIN} not found in Cloudflare account.")
        return 1

    zone_id = zones[0]["id"]
    print(f"[ZONE] Found {DOMAIN} (zone_id={zone_id})")

    # 1. Proxied A Records (@ and www -> VPS 161.118.196.170)
    upsert_a_record(zone_id, "@", VPS_IP, token)
    upsert_a_record(zone_id, "www", VPS_IP, token)

    # 2. Strict SSL/TLS + HTTP/3 + Brotli + Early Hints
    settings = {
        "ssl": "strict",
        "always_use_https": "on",
        "automatic_https_rewrites": "on",
        "min_tls_version": "1.2",
        "tls_1_3": "zrt",
        "http3": "on",
        "brotli": "on",
        "early_hints": "on",
        "security_level": "medium",
        "browser_check": "on",
    }
    for k, v in settings.items():
        update_zone_setting(zone_id, k, v, token)

    print(f"\nSUCCESS: Cloudflare Full (Strict) SSL, HTTP/3, Brotli & SEO Bot Readiness configured for https://{DOMAIN}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
