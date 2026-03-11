# OpenClaw Starter

A batteries-included workspace template for [OpenClaw](https://openclaw.ai) — the always-on AI assistant.

## What this is

A curated starting point for setting up your own OpenClaw agent. Fork this, fill in the blanks, and you have a personal AI assistant with:

- 📇 Unified contact system (WhatsApp + email + Telegram)
- 🧠 Structured memory (daily notes, long-term, people files)
- 🔒 Security policies (social engineering detection, email verification, contact gating)
- 💓 Heartbeat checks (WhatsApp digest, stale task alerts)
- 🛠️ Core scripts (memory tools, contact checks, incident logging)

## Quick start

```bash
# Clone this repo as your workspace
git clone https://github.com/YOUR_USERNAME/openclaw-starter ~/.openclaw/workspace

# Fill in the blanks
cp SOUL.md.example SOUL.md          # Who your agent is
cp USER.md.example USER.md          # Who you are
cp IDENTITY.md.example IDENTITY.md  # Agent name + avatar
cp data/contacts.example.json data/contacts.json
```

Then point OpenClaw at your workspace and start chatting.

## What to customise

| File | What to do |
|------|------------|
| `SOUL.md` | Define your agent's personality and voice |
| `USER.md` | Tell the agent about yourself |
| `IDENTITY.md` | Set the agent's name and identity |
| `MEMORY.md` | Starts empty — grows over time |
| `data/contacts.json` | Add your approved contacts |
| `HEARTBEAT.md` | Configure what to check during heartbeats |
| `TOOLS.md` | Add your API keys and service notes |

## Repo layout

```
├── AGENTS.md          # Core instructions for the agent
├── SOUL.md.example    # Personality template
├── USER.md.example    # User profile template
├── IDENTITY.md.example
├── TOOLS.md           # Service config + API notes (add your keys)
├── HEARTBEAT.md       # Periodic check config
├── MEMORY.md          # Long-term memory (starts empty)
├── data/
│   ├── contacts.example.json     # Contact system schema
│   ├── whatsapp-pending.json     # Auto-created
│   └── incidents.json            # Auto-created
├── scripts/
│   ├── check-whatsapp-contact.sh # WhatsApp contact gating
│   ├── check-email-contact.py    # Email contact lookup
│   ├── memory/                   # Memory search + extract + promote
│   ├── incidents/                # Incident logger
│   ├── tts/                      # ElevenLabs TTS voice notes
│   └── restart-webhook/          # WhatsApp webhook auto-restart
└── docs/
    └── security-decisions.md
```

## Requirements

- [OpenClaw](https://openclaw.ai) installed and running
- Node 18+ (for ClawdTalk and WebSocket clients if used)
- Python 3.10+
- API keys for services you want to use (see TOOLS.md)

## Security model

This starter ships with a contact approval system: anyone who messages your agent from an unknown number gets held until you approve them. Built-in social engineering detection. See `AGENTS.md` for the full policy.

---

Built with ❤️ by the OpenClaw community.
