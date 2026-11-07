from datetime import datetime, timedelta, timezone
from appointment_policy import AppointmentJob, decide_notification

def test_reminds_inside_window_and_ignores_later_appointment():
    now = datetime(2026, 1, 1, 9, 0, tzinfo=timezone.utc)
    near = AppointmentJob("near", "patient-a", now + timedelta(minutes=30), "sms")
    later = AppointmentJob("later", "patient-b", now + timedelta(minutes=90), "email")
    assert decide_notification(near, now).action == "reminder"
    assert decide_notification(later, now).action == "ignore"
