import os
import time
from datetime import datetime, timedelta, timezone
from appointment_policy import AppointmentJob, decision_payload, decide_notification
from infrai_queue import InfraiQueueClient

SOURCE_QUEUE = os.environ.get("APPOINTMENT_QUEUE", "appointment-events")
DLQ = os.environ.get("APPOINTMENT_DLQ", "appointment-events-dlq")

def configure_queues(client: InfraiQueueClient) -> None:
    client.create_queue(DLQ)
    client.create_queue(SOURCE_QUEUE, dead_letter_queue=DLQ, max_retries=3)

def run_once(client: InfraiQueueClient, now: datetime, max_messages: int = 5, interval_seconds: float = 0.1) -> list[dict]:
    messages = client.consume(SOURCE_QUEUE, max_messages=max_messages, visibility_timeout=30).get("messages") or []
    decisions = []
    for message in messages:
        job = AppointmentJob(**message["payload"])
        decisions.append(decision_payload(decide_notification(job, now)))
        client.ack(SOURCE_QUEUE, message["message_id"])
        time.sleep(interval_seconds)
    return decisions

def main() -> None:
    client = InfraiQueueClient()
    configure_queues(client)
    now = datetime.now(timezone.utc)
    job = AppointmentJob("appointment-001", "patient-ref-001", now + timedelta(minutes=30), "sms")
    client.publish(SOURCE_QUEUE, {"event_id": job.event_id, "patient_ref": job.patient_ref, "appointment_at": job.appointment_at.isoformat(), "channel": job.channel})
    print(run_once(client, now))

if __name__ == "__main__":
    main()
