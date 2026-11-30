from celery import shared_task
from datetime import datetime, timezone, timedelta
from models import ParkingBooking, BookingStatus
from background_tasks import send_email_task

REMINDER_MINUTES_BEFORE = 10

@shared_task
def send_parking_reminders_task():
    
    now_utc = datetime.now(timezone.utc)

    reminder_window_start = now_utc
    reminder_window_end = now_utc + timedelta(minutes=1)

    active_bookings = ParkingBooking.query.filter(
        ParkingBooking.status == BookingStatus.BOOKING_ACTIVE,
        ParkingBooking.leaving_timestamp.isnot(None)
    ).all()

    bookings_to_remind = []

    for booking in active_bookings:

        reminder_time = booking.leaving_timestamp - timedelta(minutes=REMINDER_MINUTES_BEFORE)

        if reminder_window_start <= reminder_time <= reminder_window_end:
            bookings_to_remind.append(booking)

    for booking in bookings_to_remind:
        try:
            user_email = booking.user.email
            leaving_time = booking.leaving_timestamp.isoformat()
            subject = f"Reminder: Parking Booking #{booking.id} Ending Soon"
            body = (
                f"Dear {booking.user.name},\n\n"
                f"Your parking booking #{booking.id} is ending at {leaving_time}.\n"
                f"Please release your spot on time to avoid auto-release charges.\n\n"
                "Thank you for using our parking service!"
            )
            send_email_task.delay(user_email, subject, body)
        except Exception as e:
            print(f"Failed to send reminder for booking {booking.id}: {str(e)}")