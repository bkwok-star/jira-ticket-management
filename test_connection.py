"""Test Jira connection by hitting REST API directly."""
import os
import base64
import requests
from dotenv import load_dotenv

load_dotenv()

server = os.getenv("JIRA_SERVER").rstrip("/")
email = os.getenv("JIRA_EMAIL")
token = os.getenv("JIRA_API_TOKEN")

auth_basic = base64.b64encode(f"{email}:{token}".encode()).decode()
headers_basic = {"Authorization": f"Basic {auth_basic}", "Accept": "application/json"}
headers_bearer = {"Authorization": f"Bearer {token}", "Accept": "application/json"}

# Endpoints to try (Jira 10.x may use v2 or v3; some setups use /jira path)
endpoints = [
    f"{server}/rest/api/2/myself",
    f"{server}/rest/api/3/myself",
    f"{server}/jira/rest/api/2/myself",
]

for url in endpoints:
    print(f"\nTrying {url}...")
    resp = requests.get(url, headers=headers_basic)
    if resp.ok:
        data = resp.json()
        print(f"  ✓ Connected as: {data.get('displayName', data.get('name', 'Unknown'))}")
        # Try projects
        base = url.replace("/myself", "")
        proj_resp = requests.get(f"{base}/project", headers=headers_basic)
        if proj_resp.ok:
            projects = proj_resp.json()[:5]
            print("  Visible Projects:")
            for p in projects:
                print(f"    - {p.get('key')}: {p.get('name')}")
        break
    else:
        print(f"  ✗ {resp.status_code}: {resp.text[:100]}")

else:
    # All endpoints failed - try more auth variations
    print("\nTrying Bearer token (REST API token format)...")
    resp = requests.get(f"{server}/rest/api/2/myself", headers=headers_bearer)
    if resp.ok:
        data = resp.json()
        print(f"  ✓ Connected as: {data.get('displayName', data.get('name', 'Unknown'))}")
    else:
        print(f"  ✗ Bearer failed: {resp.status_code}")

    print("\nTrying Basic auth with token as password (email:token)...")
    resp = requests.get(f"{server}/rest/api/2/myself", headers=headers_basic)
    if resp.ok:
        data = resp.json()
        print(f"  ✓ Connected as: {data.get('displayName', data.get('name', 'Unknown'))}")
    else:
        print(f"  ✗ Basic failed: {resp.status_code}")

    print("\nTrying Basic auth with token only (token:empty)...")
    auth_token_only = base64.b64encode(f"{token}:".encode()).decode()
    resp = requests.get(f"{server}/rest/api/2/myself", headers={"Authorization": f"Basic {auth_token_only}", "Accept": "application/json"})
    if resp.ok:
        data = resp.json()
        print(f"  ✓ Connected as: {data.get('displayName', data.get('name', 'Unknown'))}")
    else:
        print(f"  ✗ Token-only Basic failed: {resp.status_code}")

    print("\n→ If all failed: Uber may restrict REST API access. Check Network tab in DevTools for 'rest/api' requests to see browser auth.")
