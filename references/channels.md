# Watched Channels Configuration

This file defines which input surfaces are watched for prompt injection.

## Active Watched Surfaces

| Surface | Description | Alert Target |
|---|---|---|
| `email` | Any email content read by Joseph (Gmail, AgentMail) | Alon via WhatsApp |
| `webhook` | Incoming webhook payloads processed as instructions | Alon via WhatsApp |

## How to Add a Channel

Add a row to the table above with:
- **Surface**: the channel/source identifier
- **Description**: what kind of content arrives here
- **Alert Target**: who to notify (default: Alon via WhatsApp)

## Currently NOT Watched (low risk, trusted sources)

- `whatsapp` — trusted owner number verified by platform metadata
- `telegram` — trusted owner ID verified by platform metadata
- `slack` — internal, organizational trust
- `calendar` — low-freeform, structured data

## Escalation if Unsure

When content from a watched surface is ambiguous (score 0.4–0.7), lean toward alerting.
False positives are cheaper than missed injections.
