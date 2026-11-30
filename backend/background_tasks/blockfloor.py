from models import Floor, ParkingSpot, BookingStatus, AvailableStatus, db
from extensions import celery

@celery.task
def check_and_block_floor(floor_id: int):

    try:

        floor = Floor.query.filter_by(id=floor_id).with_for_update().first()

        if not floor:
            return

        if floor.available != AvailableStatus.PENDING:
            return

        occupied_spot = db.session.query(ParkingSpot).filter(
            ParkingSpot.floor_id == floor.id,
            ParkingSpot.available == AvailableStatus.ACTIVE,
            ParkingSpot.status != BookingStatus.SPOT_AVAILABLE
        ).with_for_update().limit(1).first()

        if not occupied_spot:

            floor.available = AvailableStatus.BLOCK
            db.session.commit()

    except Exception as e:
        db.session.rollback()
        print(f"Error blocking floor {floor_id}: {e}")

    finally:
        db.session.close()