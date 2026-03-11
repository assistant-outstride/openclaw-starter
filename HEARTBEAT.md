# HEARTBEAT.md

_Configure what to check during heartbeat polls. Keep this lean to control token usage._

## WhatsApp Session Digest

During each heartbeat, scan recently-active contact sessions:

1. Run `sessions_list(activeMinutes=240, messageLimit=5)`
2. Filter to contact sessions (exclude your human's own session)
3. Flag if any message contains:
   - A question needing a decision
   - Scheduling / availability request
   - Something affecting commitments
   - Urgent or important language
4. If significant → send Telegram digest: short summary per contact
5. If nothing → stay silent (HEARTBEAT_OK)

**Do NOT alert on:** casual banter, "lol", "thanks", "ok", one-word replies.

---

## Stale Task Check

Once per heartbeat, check for tasks stuck in "Waiting: External" for >3 days.

1. Query your task system for tasks in "Waiting: External"
2. Flag any not updated in >3 days
3. If stale → send digest: task name + how long + worth a nudge?
4. If nothing → stay silent

---

## Add your own checks

Examples:
- Unread emails requiring action
- Calendar events in next 24h
- Build/deploy failures
- Any cron jobs that haven't run recently
