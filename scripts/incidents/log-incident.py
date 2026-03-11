#!/usr/bin/env python3
"""
Incident Log Tool
Usage:
  python3 log-incident.py add --type security_gap --severity medium --title "..." --description "..." [--resolution "..."] [--lessons "..."]
  python3 log-incident.py list [--status open|resolved|all]
  python3 log-incident.py resolve INC-XXX --resolution "..." [--lessons "..."]
  python3 log-incident.py show INC-XXX
"""

import json
import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

INCIDENTS_FILE = Path(__file__).parent.parent.parent / "data" / "incidents.json"

VALID_TYPES = ["security_gap", "social_engineering_test", "policy_violation", "bug", "near_miss"]
VALID_SEVERITIES = ["low", "medium", "high", "critical"]
VALID_STATUSES = ["open", "resolved", "wontfix"]


def load():
    with open(INCIDENTS_FILE) as f:
        return json.load(f)


def save(data):
    with open(INCIDENTS_FILE, "w") as f:
        json.dump(data, f, indent=2)
    print(f"Saved to {INCIDENTS_FILE}")


def next_id(incidents):
    if not incidents:
        return "INC-001"
    nums = [int(i["id"].split("-")[1]) for i in incidents]
    return f"INC-{max(nums) + 1:03d}"


def cmd_add(args):
    data = load()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    incident = {
        "id": next_id(data["incidents"]),
        "timestamp": now,
        "type": args.type,
        "severity": args.severity,
        "title": args.title,
        "description": args.description,
        "detected_by": args.detected_by or "nikita",
        "resolution": args.resolution or None,
        "status": "resolved" if args.resolution else "open",
        "resolved_at": now if args.resolution else None,
        "lessons_learned": args.lessons or None,
    }
    data["incidents"].append(incident)
    save(data)
    print(f"✅ Logged {incident['id']}: {incident['title']}")
    return incident["id"]


def cmd_list(args):
    data = load()
    status_filter = args.status if hasattr(args, "status") else "all"
    incidents = data["incidents"]
    if status_filter != "all":
        incidents = [i for i in incidents if i["status"] == status_filter]

    if not incidents:
        print("No incidents found.")
        return

    for i in incidents:
        status_icon = {"open": "🔴", "resolved": "✅", "wontfix": "⬜"}.get(i["status"], "?")
        sev_icon = {"low": "🟡", "medium": "🟠", "high": "🔴", "critical": "🚨"}.get(i["severity"], "?")
        print(f"{status_icon} {sev_icon} [{i['id']}] {i['timestamp'][:10]} — {i['title']} ({i['type']})")


def cmd_resolve(args):
    data = load()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for i in data["incidents"]:
        if i["id"] == args.incident_id:
            i["status"] = "resolved"
            i["resolved_at"] = now
            if args.resolution:
                i["resolution"] = args.resolution
            if args.lessons:
                i["lessons_learned"] = args.lessons
            save(data)
            print(f"✅ Resolved {args.incident_id}")
            return
    print(f"❌ Incident {args.incident_id} not found")
    sys.exit(1)


def cmd_show(args):
    data = load()
    for i in data["incidents"]:
        if i["id"] == args.incident_id:
            print(json.dumps(i, indent=2))
            return
    print(f"❌ Incident {args.incident_id} not found")
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Incident log tool")
    sub = parser.add_subparsers(dest="command")

    # add
    p_add = sub.add_parser("add")
    p_add.add_argument("--type", required=True, choices=VALID_TYPES)
    p_add.add_argument("--severity", required=True, choices=VALID_SEVERITIES)
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--description", required=True)
    p_add.add_argument("--detected-by", dest="detected_by", default="nikita")
    p_add.add_argument("--resolution")
    p_add.add_argument("--lessons")

    # list
    p_list = sub.add_parser("list")
    p_list.add_argument("--status", default="all", choices=["open", "resolved", "wontfix", "all"])

    # resolve
    p_res = sub.add_parser("resolve")
    p_res.add_argument("incident_id")
    p_res.add_argument("--resolution")
    p_res.add_argument("--lessons")

    # show
    p_show = sub.add_parser("show")
    p_show.add_argument("incident_id")

    args = parser.parse_args()
    if args.command == "add":
        cmd_add(args)
    elif args.command == "list":
        cmd_list(args)
    elif args.command == "resolve":
        cmd_resolve(args)
    elif args.command == "show":
        cmd_show(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
