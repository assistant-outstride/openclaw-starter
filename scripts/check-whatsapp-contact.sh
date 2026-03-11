#!/bin/bash
# check-whatsapp-contact.sh
# Usage: check-whatsapp-contact.sh <sender_number> [message_excerpt]
# Returns: 0 (allow) or 1 (hold/deny)
# Prints JSON result to stdout (includes name, scope, context fields when available)
# Unknown senders: logs to pending requests, rate-limits, notifies Ben on Telegram

SENDER="$1"
EXCERPT="${2:-[no excerpt]}"
WORKSPACE="$(dirname "$0")/.."
CONTACTS_FILE="$WORKSPACE/data/contacts.json"
PENDING_FILE="$WORKSPACE/data/whatsapp-pending.json"

# Telegram config
TELEGRAM_BOT_TOKEN="$(python3 -c "import json; d=json.load(open(\"$HOME/.openclaw/openclaw.json\")); print(d['channels']['telegram']['botToken'])" 2>/dev/null)"
TELEGRAM_CHAT_ID="238606170"

# Rate limits
MAX_PER_SENDER_24H=3     # max notifications per sender in 24h
MAX_TOTAL_PER_HOUR=10    # circuit breaker: max total unknown notifications per hour

if [ -z "$SENDER" ]; then
  echo '{"decision":"error","reason":"no_sender_provided"}'
  exit 2
fi

if [ ! -f "$CONTACTS_FILE" ]; then
  echo '{"decision":"error","reason":"contacts_file_missing"}'
  exit 2
fi

RESULT=$(WA_SENDER="$SENDER" WA_EXCERPT="$EXCERPT" python3 << PYEOF
import json, sys, datetime, os

sender = os.environ["WA_SENDER"]
excerpt = os.environ["WA_EXCERPT"]
now = datetime.datetime.utcnow().isoformat() + "Z"
now_ts = datetime.datetime.utcnow().timestamp()

# --- Load unified contacts ---
data = json.load(open("$CONTACTS_FILE"))
contacts = data.get("contacts", [])

def match_whatsapp(number, sender):
    """Exact or prefix match on WhatsApp number."""
    if number == sender:
        return True
    if len(number) > 6 and sender.startswith(number[:7]):
        return True
    return False

# Find contact by WhatsApp number
matched = None
for c in contacts:
    wa = c.get("channels", {}).get("whatsapp", {}).get("number")
    if wa and match_whatsapp(wa, sender):
        matched = c
        break

if matched:
    status = matched.get("status", "unknown")
    scope = matched.get("scope", "none")
    name = matched.get("name", sender)
    context = matched.get("context", "")
    memory_ref = matched.get("memory_ref")

    if status == "approved":
        result = {"decision": "allow", "reason": "approved_contact", "name": name, "scope": scope}
        if context:
            result["context"] = context
        if memory_ref:
            result["memory_ref"] = memory_ref
        print(json.dumps(result))
    elif status == "blocked":
        print(json.dumps({"decision": "deny", "reason": "blocked_contact", "name": name}))
    else:
        print(json.dumps({"decision": "hold", "reason": "unknown_status", "name": name}))
    sys.exit(0)

# --- Unknown sender: check rate limits ---
pending_path = "$PENDING_FILE"
try:
    pending_data = json.load(open(pending_path))
except:
    pending_data = {"requests": []}

requests_list = pending_data.get("requests", [])
cutoff_24h = now_ts - 86400
cutoff_1h = now_ts - 3600

# If sender already has an unresolved pending request, go silent
already_pending = any(
    r.get("sender_id") == sender and r.get("decision") is None
    for r in requests_list
)
if already_pending:
    print(json.dumps({
        "decision": "hold_silent",
        "reason": "already_pending",
        "name": None,
        "scope": None,
        "should_notify": False
    }))
    sys.exit(0)

# Count this sender in last 24h
sender_count = sum(
    1 for r in requests_list
    if r.get("sender_id") == sender
    and datetime.datetime.fromisoformat(r["requested_at"].rstrip("Z")).timestamp() > cutoff_24h
)

# Total unknown notifications in last hour
total_hour = sum(
    1 for r in requests_list
    if datetime.datetime.fromisoformat(r["requested_at"].rstrip("Z")).timestamp() > cutoff_1h
    and r.get("status") == "notified"
)

should_notify = (sender_count < $MAX_PER_SENDER_24H) and (total_hour < $MAX_TOTAL_PER_HOUR)

req = {
    "id": f"req-{int(now_ts)}",
    "sender_id": sender,
    "message_excerpt": excerpt[:200],
    "requested_at": now,
    "status": "notified" if should_notify else "rate_limited",
    "decision": None,
    "decided_at": None
}
requests_list.append(req)
pending_data["requests"] = requests_list

if len(requests_list) > 500:
    pending_data["requests"] = requests_list[-500:]

with open(pending_path, "w") as f:
    json.dump(pending_data, f, indent=2)

print(json.dumps({
    "decision": "hold",
    "reason": "unknown_sender",
    "name": None,
    "scope": None,
    "should_notify": should_notify,
    "sender_count_24h": sender_count,
    "total_hour": total_hour,
    "request_id": req["id"]
}))
PYEOF
)

echo "$RESULT"

DECISION=$(echo "$RESULT" | python3 -c "import json,sys; print(json.load(sys.stdin)['decision'])" 2>/dev/null)
SHOULD_NOTIFY=$(echo "$RESULT" | python3 -c "import json,sys; print(json.load(sys.stdin).get('should_notify', False))" 2>/dev/null)
REQUEST_ID=$(echo "$RESULT" | python3 -c "import json,sys; print(json.load(sys.stdin).get('request_id', ''))" 2>/dev/null)

# Notify Ben if unknown and under rate limit
if [ "$DECISION" = "hold" ] && [ "$SHOULD_NOTIFY" = "True" ] && [ -n "$TELEGRAM_BOT_TOKEN" ]; then
  MSG="📱 *New WhatsApp from unknown contact*%0A%0ASender: \`${SENDER}\`%0AMessage: \"${EXCERPT}\"%0ARequest ID: \`${REQUEST_ID}\`%0A%0AWhitelist?%0A✅ yes + scope (general-admin / personal-contact / professional-contact)%0A❌ no%0A🚫 block"
  curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
    -d "chat_id=${TELEGRAM_CHAT_ID}" \
    -d "text=${MSG}" \
    -d "parse_mode=Markdown" \
    > /dev/null 2>&1
fi

if [ "$DECISION" = "allow" ]; then
  exit 0
else
  exit 1
fi
