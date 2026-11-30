from sqlalchemy.orm import selectinload
from celery import shared_task
from datetime import datetime, timezone, timedelta
from models import (
    db, ParkingBooking, BookingStatus, ParkingSpot, Floor, 
)
from extensions import redis_client
from background_tasks import (
    check_and_block_spot, check_and_delete_spot,
    check_and_block_floor, check_and_delete_floor,
    check_and_block_lot, check_and_delete_lot,
    send_email_task
)

AUTO_RELEASE_GRACE_MINUTES = 5

@shared_task
def auto_release_expired_bookings_task():
    now_utc = datetime.now(timezone.utc)
    grace_delta = timedelta(minutes=AUTO_RELEASE_GRACE_MINUTES)

    expired_bookings = (
        ParkingBooking.query.options(
            selectinload(ParkingBooking.spot)
            .selectinload(ParkingSpot.floor)
            .selectinload(Floor.parking_lot)
        )
        .filter(
            ParkingBooking.status == BookingStatus.BOOKING_ACTIVE,
            ParkingBooking.leaving_timestamp.isnot(None)
        )
        .all()
    )

    for booking in expired_bookings:
        try:
            if booking.leaving_timestamp + grace_delta > now_utc:
                continue

            spot = booking.spot
            floor = spot.floor
            lot = floor.parking_lot

            overlapping = ParkingBooking.query.filter(
                ParkingBooking.spot_id == spot.id,
                ParkingBooking.id != booking.id,
                ParkingBooking.status == BookingStatus.BOOKING_ACTIVE,
                ParkingBooking.parking_timestamp < now_utc
            ).first()
            if overlapping:
                continue

            booking.status = BookingStatus.BOOKING_COMPLETED
            if not booking.actual_leaving_timestamp:
                booking.actual_leaving_timestamp = now_utc
            spot.status = BookingStatus.SPOT_AVAILABLE

            db.session.commit()

            floor_key = f"floor:{floor.id}:available_spots"
            if redis_client.exists(floor_key):
                redis_client.incr(floor_key)
            else:
                actual = db.session.query(ParkingSpot).filter(
                    ParkingSpot.floor_id == floor.id,
                    ParkingSpot.status == BookingStatus.SPOT_AVAILABLE
                ).count()
                redis_client.setex(floor_key, 300, actual)

            for key in [
                f"user:{booking.user_id}:active_booking",
                f"user:{booking.user_id}:released_records:v1",
                f"user:{booking.user_id}:active_dashboard:v1"
            ]:
                try:
                    redis_client.delete(key)
                except Exception:
                    pass

            subject = f"Booking #{booking.id} Auto-Released"
            body = (
                f"Your parking booking #{booking.id} was automatically released at {now_utc.isoformat()}.\n"
                f"Total cost: {booking.get_total_cost} {booking.currency}\n\n"
                "Thank you for using our parking service!"
            )
            send_email_task.delay(booking.user.email, subject, body)

            check_and_block_spot.delay(spot.id)
            check_and_delete_spot.delay(spot.id)
            check_and_block_floor.delay(floor.id)
            check_and_delete_floor.delay(floor.id)
            check_and_block_lot.delay(lot.id)
            check_and_delete_lot.delay(lot.id)

        except Exception as e:
            db.session.rollback()
            print(f"Failed to auto-release booking {booking.id}: {str(e)}")
        finally:
            db.session.close()