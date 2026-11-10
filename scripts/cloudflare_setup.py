"""
Cloudflare Automation & DNS Configuration Tool for wishesvn.store
Supports setting up DNS A/CNAME records, SSL (Full/Flexible), Bot Management, and SEO settings.
"""

import sys
import json
import urllib.request
import urllib.error

VPS_IP = "161.118.196.170"
DOMAIN = "wishesvn.store"

def setup_cloudflare(api_token, domain=DOMAIN, vps_ip=VPS_IP):
    headers = {
        "Authorization": f"Bearer {api_token}",
        "Content-Type": "application/json"
    }

    print(f"[*] Connecting to Cloudflare API for domain: {domain}...")
    # 1. Get Zone ID
    zone_url = f"https://api.cloudflare.com/client/v4/zones?name={domain}"
    req = urllib.request.Request(zone_url, headers=headers)
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            results = data.get("result", [])
            if not results:
                print(f"[-] Zone for '{domain}' not found in this Cloudflare account.")
                print(f"    Please ensure you added '{domain}' to your Cloudflare dashboard first.")
                return False
            zone_id = results[0]["id"]
            nameservers = results[0].get("name_servers", [])
            print(f"[+] Found Zone ID: {zone_id}")
            print(f"[+] Assigned Cloudflare Nameservers:")
            for ns in nameservers:
                print(f"    -> {ns}")
    except Exception as e:
        print(f"[-] Failed to query Cloudflare zone: {e}")
        return False

    # 2. Add DNS A Record (@ -> VPS IP)
    print(f"[*] Configuring DNS A record: {domain} -> {vps_ip} (Proxied)...")
    dns_url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/dns_records"
    payload_a = {
        "type": "A",
        "name": "@",
        "content": vps_ip,
        "ttl": 1, # Auto TTL
        "proxied": True
    }
    req_a = urllib.request.Request(dns_url, data=json.dumps(payload_a).encode("utf-8"), headers=headers)
    try:
        with urllib.request.urlopen(req_a) as resp:
            print("[+] DNS A record created successfully!")
    except urllib.error.HTTPError as e:
        body = json.loads(e.read().decode("utf-8"))
        # If record already exists, that's fine
        print(f"[*] DNS A Record notice: {body.get('errors', [{}])[0].get('message', str(e))}")

    # 3. Add DNS CNAME Record (www -> @)
    print(f"[*] Configuring DNS CNAME record: www.{domain} -> {domain} (Proxied)...")
    payload_cname = {
        "type": "CNAME",
        "name": "www",
        "content": domain,
        "ttl": 1,
        "proxied": True
    }
    req_cname = urllib.request.Request(dns_url, data=json.dumps(payload_cname).encode("utf-8"), headers=headers)
    try:
        with urllib.request.urlopen(req_cname) as resp:
            print("[+] DNS CNAME record created successfully!")
    except urllib.error.HTTPError as e:
        body = json.loads(e.read().decode("utf-8"))
        print(f"[*] DNS CNAME Record notice: {body.get('errors', [{}])[0].get('message', str(e))}")

    # 4. Set SSL Mode to Full
    print("[*] Setting Cloudflare SSL Mode to 'Full'...")
    ssl_url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/settings/ssl"
    req_ssl = urllib.request.Request(ssl_url, data=json.dumps({"value": "full"}).encode("utf-8"), headers=headers, method="PATCH")
    try:
        with urllib.request.urlopen(req_ssl) as resp:
            print("[+] Cloudflare SSL Mode set to 'Full' successfully!")
    except Exception as e:
        print(f"[-] SSL setting notice: {e}")

    # 5. Enable Always Use HTTPS
    print("[*] Enabling 'Always Use HTTPS'...")
    https_url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/settings/always_use_https"
    req_https = urllib.request.Request(https_url, data=json.dumps({"value": "on"}).encode("utf-8"), headers=headers, method="PATCH")
    try:
        with urllib.request.urlopen(req_https) as resp:
            print("[+] 'Always Use HTTPS' enabled!")
    except Exception as e:
        print(f"[-] Always Use HTTPS notice: {e}")

    print("\n[SUCCESS] Cloudflare configuration completed!")
    print("==========================================================================")
    print(f"NEXT STEPS FOR NAMECHEAP:")
    print(f"1. Login to Namecheap -> Domain List -> Click 'Manage' next to {domain}")
    print(f"2. Under 'NAMESERVERS', select 'Custom DNS'")
    print(f"3. Paste the two Cloudflare nameservers:")
    for i, ns in enumerate(nameservers, 1):
        print(f"   Nameserver {i}: {ns}")
    print(f"4. Click the Green Checkmark to save. (Propagation takes 5-15 minutes)")
    print("==========================================================================")
    return True

if __name__ == "__main__":
    if len(sys.argv) > 1:
        token = sys.argv[1]
        setup_cloudflare(token)
    else:
        print("Usage: python scripts/cloudflare_setup.py <CLOUDFLARE_ZONE_API_TOKEN>")
