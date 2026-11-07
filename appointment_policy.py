from dataclasses import dataclass
from datetime import datetime
from typing import Literal

@dataclass(frozen=True)
class AppointmentJob:
    event_id: str
    patient_ref: str
    appointment_at: datetime
    channel: Literal["sms", "email"]

@dataclass(frozen=True)
class NotificationDecision:
    event_id: str
    action: Literal["reminder", "ignore"]
    channel: Literal["sms", "email"]
    patient_ref: str

def decide_notification(job: AppointmentJob, now: datetime, window_minutes: int = 60) -> NotificationDecision:
    if now.tzinfo is None or job.appointment_at.tzinfo is None:
        raise ValueError("appointment times must include a timezone")
    minutes_until = (job.appointment_at - now).total_seconds() / 60
    action = "reminder" if 0 <= minutes_until <= window_minutes else "ignore"
    return NotificationDecision(job.event_id, action, job.channel, job.patient_ref)

def decision_payload(decision: NotificationDecision) -> dict[str, str]:
    return {"event_id": decision.event_id, "action": decision.action, "channel": decision.channel, "patient_ref": decision.patient_ref}
