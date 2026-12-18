# deliverability-monitor

Know what your inbox placement actually is, per ESP and per sending domain, before your reps notice. The service maintains a small panel of seed addresses across Gmail and Outlook, sends a tagged test message through each ESP/domain combination on a schedule, then polls each seed mailbox over IMAP/Graph and records whether the message landed in inbox, spam, promotions, or never arrived. The result is a time series you can alert on.

> **Status:** implemented today are the SendGrid and Postmark senders, subject-tag classification, run bookkeeping and the API, all tested end-to-end in mock mode. Not built yet: the Gmail and Outlook mailbox pollers (only a mock poller exists), the scheduler and the drop alert. See [Roadmap](#roadmap).

## The GTM problem this solves

Deliverability is the iceberg under outbound: when it goes wrong, reply rates collapse and nobody knows why for two weeks. Vendors like GlockApps charge for what is, structurally, a cron job + an IMAP poller + a database. This is that, in a form that runs on your own infrastructure with seeds you control.

## Quick start

```bash
cp .env.example .env  # add ESP keys + seed mailbox creds (or leave blank for mock mode)
docker compose up --build
# Trigger a test run:
curl -X POST http://localhost:8000/runs
# Get the latest results:
curl http://localhost:8000/runs/latest | jq
```

## How it works

```mermaid
flowchart LR
    A[Scheduler<br/>every 6h] --> B[Send seed batch]
    B -->|via SendGrid| C[Seed mailboxes]
    B -->|via Postmark| C
    B -->|via raw SMTP| C
    A --> D[Poll mailboxes<br/>after 10 min]
    D --> E[Classify placement<br/>inbox / spam / promotions / missing]
    E --> F[(Postgres)]
    F --> G[Aggregate by ESP<br/>x sending domain x mailbox provider]
    G --> H[GET /runs/:id<br/>Slack alert if drop]
```

## Layout

```
src/deliverability/
  senders/         sendgrid.py, postmark.py, mock.py
  pollers/         mock.py (real IMAP/Graph pollers on the roadmap)
  classify.py      Subject-tag matching, folder classification
  run.py           One run: send seeds, poll, record placements
  api.py           FastAPI: trigger + read endpoints
  models.py        SQLAlchemy: SeedSend, Placement, Run
```

## Design choices

**Subject tag is the join key.** Each seed message carries a unique `[DM-<run_id>-<esp>-<domain>-<mailbox>]` tag in the subject. Polling looks for the tag, not the To: header (folder moves preserve the tag). This is the part that everyone gets wrong on the first try.

**Polling delay (planned).** Gmail's spam filter applies on receive but folder moves can be delayed, so the real pollers should wait about 10 minutes and re-poll once after another 5.

**Mock mode for evaluators.** With `DM_MODE=mock` the senders and pollers return canned data so the full pipeline is testable without real ESP keys.

## What 'placement dropped' will look like (planned)

The intended alert fires when, for any (esp, sending_domain, mailbox_provider) triple, the rolling 24h inbox rate falls more than `ALERT_DROP_PCT` from the rolling 7d baseline. The default is 15%, and `ALERT_DROP_PCT` and `SLACK_WEBHOOK_URL` already exist in the config; the alert logic itself is not written yet.

## Roadmap

1. Gmail IMAP and Outlook (Microsoft Graph) pollers.
2. Scheduler for recurring runs.
3. Rolling 24h vs. 7d drop alert posted to a Slack webhook.

MIT.
