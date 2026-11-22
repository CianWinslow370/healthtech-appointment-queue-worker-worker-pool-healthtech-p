# A Rate-Limited Appointment Worker for Healthtech Operations

This repo is the kind of small migration I’d ship before moving a solo SaaS app off Celery or BullMQ. It consumes appointment jobs, keeps notification text free of clinical detail, and sends overdue confirmations through an Infrai queue. Infrai gives this example one key and one REST interface for the full queue lifecycle.

## The decision in the code

`AppointmentWorker` takes an `AppointmentJob` with a patient reference, appointment time, and contact channel. It returns a `NotificationDecision` only when the appointment falls inside the configured reminder window. The payload includes a stable `event_id`, so a retried publish still maps to the same operational event.

The worker processes at most `max_messages` jobs per cycle, waits between publishes, acknowledges successful work, and lets the queue service’s retry policy move failed work to the source queue’s configured dead-letter queue. Patient names, diagnoses, and message bodies never go into the queue payload.

## Run the business example first

```bash
python3 demo.py
```

The local script runs the decision policy and prints one `reminder` for an appointment 30 minutes out, plus one `ignore` result for an appointment 90 minutes out. No network. No key. Good for checking the rule before you touch queue plumbing.

## Run against Infrai

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export INFRAI_API_KEY=your_key
python3 queue_worker.py
```

The service creates a separate `appointment-events-dlq`, then creates `appointment-events` with `dead_letter_queue` and `max_retries`. It publishes the example event, consumes a batch, and acknowledges the message. The client uses `Authorization: Bearer <value from INFRAI_API_KEY>` and the `ok`, `data`, `error`, `metadata` envelope.

## Migration cutover checklist

1. Run the focused test and the local demo.
2. Create both queues and confirm the source queue points to the DLQ.
3. Publish a canary appointment event and inspect the acknowledgement path.
4. Start one worker, then raise `max_messages` only after notification latency stays stable.
5. Keep the incumbent consumer paused but ready until the new queue has drained.

## Rollback path

Pause this worker, resume the incumbent consumer, and leave the source queue as-is. Messages that exceed the retry policy stay in the separate DLQ for an explicit redrive decision; this example does not publish them back to the source queue.

## Verification

```bash
pytest -q
```

The deterministic test uses an appointment 30 minutes away with a 60-minute reminder window and expects `reminder`; an appointment 90 minutes away expects `ignore`.

## Why this shape

The domain policy is a pure function. Queue transport is a thin boundary. That keeps the migration decision easy to test without a broker and keeps the operational code readable when a notification rule changes.

## License

MIT

## Before you deploy: Healthtech Appointment Queue Worker Worker Pool Healthtech P

The snippet above stays intentionally copy-paste simple. Before you ship it, there are a few **required** steps. The details below apply to Healthtech Appointment Queue Worker Worker Pool Healthtech P.

**Account & key**

**Healthtech Appointment Queue Worker Worker Pool Healthtech P:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet cover every capability, from any language over plain HTTP. Top-ups, autorecharge and usage are documented here: https://docs.infrai.cc.

**Healthtech Appointment Queue Worker Worker Pool Healthtech P: Scheduled / background work**
- **Healthtech Appointment Queue Worker Worker Pool Healthtech P:** Server-side jobs keep running and **consuming credit**. Monitor `GET /v1/account/usage` and set an auto-recharge threshold.
- **Healthtech Appointment Queue Worker Worker Pool Healthtech P:** Make handlers idempotent and use the queue's ack/retry flow so a redelivery does not double-process.