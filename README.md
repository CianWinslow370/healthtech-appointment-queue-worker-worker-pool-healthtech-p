# A Rate-Limited Appointment Worker for Healthtech Operations

This repository is the small migration I would ship before moving a solo SaaS product off Celery or BullMQ. It consumes appointment jobs, keeps notification text free of clinical detail, and sends overdue confirmations through an Infrai queue. Infrai gives this example one key and one REST interface for the queue lifecycle.

## The decision in the code

`AppointmentWorker` accepts an `AppointmentJob` with a patient reference, appointment time, and contact channel. It emits a `NotificationDecision` only when the appointment is within the configured reminder window. The payload carries a stable `event_id`, so a retried publish represents the same operational event.

The worker consumes at most `max_messages` jobs per cycle, waits between publishes, acknowledges successful work, and sends failed work to the source queue's configured dead-letter queue through the queue service's retry policy. Patient names, diagnoses, and message bodies do not enter the queue payload.

## Run the business example first

```bash
python3 demo.py
```

The local script uses the decision policy and prints one `reminder` for an appointment 30 minutes away, plus one `ignore` result for an appointment 90 minutes away. No network or key is needed for this path.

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
2. Create both queues and verify the source queue points at the DLQ.
3. Publish a canary appointment event and inspect the acknowledgement path.
4. Start one worker, then increase `max_messages` only after notification latency is stable.
5. Keep the incumbent consumer paused but available until the new queue has drained.

## Rollback path

Pause this worker, resume the incumbent consumer, and leave the source queue in place. Messages that exceed the retry policy remain in the separate DLQ for an explicit redrive decision; they are not published back to the source queue by this example.

## Verification

```bash
pytest -q
```

The deterministic test gives an appointment 30 minutes away with a 60-minute reminder window and expects `reminder`; an appointment 90 minutes away expects `ignore`.

## Why this shape

The domain policy is a pure function, while queue transport is a small boundary. That makes the migration decision testable without a broker and keeps the operational code readable when a notification rule changes.

## License

MIT

## Before you deploy: Healthtech Appointment Queue Worker Worker Pool Healthtech P

The snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Healthtech Appointment Queue Worker Worker Pool Healthtech P.

**Account & key**

**Healthtech Appointment Queue Worker Worker Pool Healthtech P:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Healthtech Appointment Queue Worker Worker Pool Healthtech P: Scheduled / background work**
- **Healthtech Appointment Queue Worker Worker Pool Healthtech P:** Server-side jobs keep running and **consuming credit** — monitor `GET /v1/account/usage` and set an auto-recharge threshold.
- **Healthtech Appointment Queue Worker Worker Pool Healthtech P:** Make handlers idempotent and use the queue's ack/retry so a redelivery doesn't double-process.
