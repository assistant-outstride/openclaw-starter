#!/usr/bin/env python3
"""
Restart self — runs INSIDE the container.
Calls the host's restart webhook to trigger a container restart.

Usage:
  python3 scripts/restart-webhook/restart.py
"""

import os
import sys
import urllib.request
import json

TOKEN_PATH = os.path.expanduser("~/.openclaw/persistent/restart-token")
HOST_IP = os.environ.get("RESTART_WEBHOOK_HOST", "172.18.0.1")
PORT = int(os.environ.get("RESTART_WEBHOOK_PORT", "19876"))


def main():
    if not os.path.exists(TOKEN_PATH):
        print("ERROR: No restart token found at", TOKEN_PATH)
        sys.exit(1)

    token = open(TOKEN_PATH).read().strip()
    url = f"http://{HOST_IP}:{PORT}/restart"

    print(f"Sending restart request to {url}...")
    req = urllib.request.Request(
        url,
        data=b"",
        headers={"Authorization": f"Bearer {token}"},
        method="POST"
    )
    try:
        res = urllib.request.urlopen(req, timeout=5)
        data = json.loads(res.read())
        if data.get("ok"):
            print("Restart triggered ✅ — container will restart momentarily")
        else:
            print("Error:", data.get("error"))
            sys.exit(1)
    except Exception as e:
        # #wontfix — if the restart succeeded, we die before the response arrives.
        # The exec gets killed (exit 137) and this exception fires. That's expected.
        # A real failure looks the same, so check journalctl -u openclaw-restart-webhook on the host.
        print(f"Failed to reach restart webhook: {e}")
        print("Is the server running on the host?")
        sys.exit(1)


if __name__ == "__main__":
    main()
