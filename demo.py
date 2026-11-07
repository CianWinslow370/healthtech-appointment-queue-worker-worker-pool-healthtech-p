from datetime import datetime, timedelta, timezone
from appointment_policy import AppointmentJob, decision_payload, decide_notification

def main() -> None:
    now = datetime(2026, 1, 1, 9, 0, tzinfo=timezone.utc)
    jobs = [AppointmentJob("appointment-001", "patient-ref-001", now + timedelta(minutes=30), "sms"), AppointmentJob("appointment-002", "patient-ref-002", now + timedelta(minutes=90), "email")]
    for job in jobs:
        print(decision_payload(decide_notification(job, now)))

if __name__ == "__main__":
    main()
