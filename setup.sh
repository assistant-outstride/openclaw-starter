#!/bin/bash
# OpenClaw Starter — Quick Setup

echo "🦞 OpenClaw Starter Setup"
echo "========================="
echo ""

WORKSPACE="$(cd "$(dirname "$0")" && pwd)"

# Copy example files if real ones don't exist
for f in SOUL USER IDENTITY; do
  if [ ! -f "$WORKSPACE/${f}.md" ] && [ -f "$WORKSPACE/${f}.md.example" ]; then
    cp "$WORKSPACE/${f}.md.example" "$WORKSPACE/${f}.md"
    echo "✓ Created ${f}.md from example — fill it in!"
  fi
done

if [ ! -f "$WORKSPACE/data/contacts.json" ] && [ -f "$WORKSPACE/data/contacts.example.json" ]; then
  cp "$WORKSPACE/data/contacts.example.json" "$WORKSPACE/data/contacts.json"
  echo "✓ Created data/contacts.json — add your contacts!"
fi

echo ""
echo "Next steps:"
echo "  1. Edit SOUL.md    — define your agent's personality"
echo "  2. Edit USER.md    — tell the agent about yourself"
echo "  3. Edit data/contacts.json — add your approved contacts"
echo "  4. Edit TOOLS.md   — add your API keys and services"
echo "  5. Point OpenClaw at this workspace and start chatting"
echo ""
echo "Docs: https://openclaw.ai"
