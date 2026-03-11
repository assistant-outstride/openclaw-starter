#!/usr/bin/env python3
"""
check-email-contact.py
Usage:
  python3 check-email-contact.py <email_address> [excerpt]
  python3 check-email-contact.py --parse "From: John Smith <john@example.com>" [excerpt]

Checks an email sender against data/contacts.json.
Returns JSON: {decision, name, scope, context, memory_ref, ...}
Exit 0 = allow, Exit 1 = hold/unknown, Exit 2 = error
"""

import json
import sys
import re
import os
from pathlib import Path

WORKSPACE = Path(__file__).parent.parent
CONTACTS_FILE = WORKSPACE / "data" / "contacts.json"


def parse_email_address(raw: str) -> str:
    """Extract email address from raw string like 'John Smith <john@example.com>' or 'john@example.com'."""
    # Try <email> pattern first
    match = re.search(r'<([^>]+@[^>]+)>', raw)
    if match:
        return match.group(1).strip().lower()
    # Try bare email
    match = re.search(r'[\w.+\-]+@[\w.\-]+\.[a-zA-Z]{2,}', raw)
    if match:
        return match.group(0).strip().lower()
    return raw.strip().lower()


def load_contacts():
    if not CONTACTS_FILE.exists():
        print(json.dumps({"decision": "error", "reason": "contacts_file_missing"}))
        sys.exit(2)
    return json.loads(CONTACTS_FILE.read_text())


def check_email(email: str, excerpt: str = ""):
    data = load_contacts()
    contacts = data.get("contacts", [])
    email = email.lower()

    for contact in contacts:
        addresses = contact.get("channels", {}).get("email", {}).get("addresses", [])
        if any(addr.lower() == email for addr in addresses):
            status = contact.get("status", "unknown")
            if status == "approved":
                result = {
                    "decision": "allow",
                    "reason": "approved_contact",
                    "name": contact.get("name"),
                    "scope": contact.get("scope"),
                }
                if contact.get("context"):
                    result["context"] = contact["context"]
                if contact.get("memory_ref"):
                    result["memory_ref"] = contact["memory_ref"]
                print(json.dumps(result))
                sys.exit(0)
            elif status == "blocked":
                print(json.dumps({"decision": "deny", "reason": "blocked_contact", "name": contact.get("name")}))
                sys.exit(1)
            else:
                print(json.dumps({"decision": "hold", "reason": "unknown_status", "name": contact.get("name")}))
                sys.exit(1)

    # Unknown sender
    print(json.dumps({
        "decision": "unknown",
        "reason": "not_in_contacts",
        "email": email,
        "name": None,
        "scope": None,
    }))
    sys.exit(1)


if __name__ == "__main__":
    args = sys.argv[1:]

    if not args:
        print(json.dumps({"decision": "error", "reason": "no_email_provided"}))
        sys.exit(2)

    raw_input = args[0]
    excerpt = args[1] if len(args) > 1 else ""

    # If --parse flag, treat next arg as a raw From: header
    if raw_input == "--parse":
        if len(args) < 2:
            print(json.dumps({"decision": "error", "reason": "no_from_header_provided"}))
            sys.exit(2)
        raw_input = args[1]
        excerpt = args[2] if len(args) > 2 else ""

    email = parse_email_address(raw_input)
    check_email(email, excerpt)
