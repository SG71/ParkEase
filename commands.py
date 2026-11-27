from flask.cli import AppGroup
from geoalchemy2.elements import WKTElement
from extensions import db
from models import (
    Admin,
    AvailableStatus,
    BookingStatus,
    Floor,
    ParkingBooking,
    ParkingLot,
    ParkingSpot,
    User,
    UserType,
)
from sqlalchemy import or_
from werkzeug.security import generate_password_hash
from zxcvbn import zxcvbn
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import click
#flask db-commands create-admin``
commands = AppGroup('db-commands')

@commands.command('create-admin')
def create_admin():
    with db.session.begin():
        admin = Admin(id = 1, username="Admin", password="qwert12345")
        db.session.add(admin)
        click.echo("Admin user created successfully.")


@click.command("seed-demo")
@click.option(
    "--password",
    envvar="Sush@ntGupt1",
    prompt="Password for the demo accounts",
    hide_input=True,
    confirmation_prompt=True,
)
def seed_demo(password):
    """Create reusable local demo users, locations, spaces, and bookings."""
    if len(password) < 12 or zxcvbn(password)["score"] < 3:
        raise click.BadParameter("Choose a strong password of at least 12 characters.")

    now = datetime.now(timezone.utc)
    demo_accounts = (
        {
            "name": "ParkEase Demo Customer",
            "email": "demo.user@parkease.test",
            "phone_no": "+12025550111",
            "user_type": UserType.PARKING_USER,
            "latitude": 37.7895,
            "longitude": -122.4057,
        },
        {
            "name": "ParkEase Demo Merchant",
            "email": "demo.merchant@parkease.test",
            "phone_no": "+12025550112",
            "user_type": UserType.PARKING_MERCHANT,
            "latitude": None,
            "longitude": None,
        },
    )

    users = {}
    created_users = 0
    for account in demo_accounts:
        user = User.query.filter(
            or_(
                User.email == account["email"],
                User.phone_no == account["phone_no"],
            )
        ).first()
        if user:
            if (
                user.email != account["email"]
                or user.phone_no != account["phone_no"]
                or user.user_type != account["user_type"]
            ):
                raise click.ClickException(
                    f"Seed account identity conflicts with existing data: {account['email']}"
                )
        else:
            point = None
            if account["latitude"] is not None:
                point = WKTElement(
                    f"POINT({account['longitude']} {account['latitude']})",
                    srid=4326,
                )
            user = User(
                name=account["name"],
                email=account["email"],
                password=generate_password_hash(password),
                phone_no=account["phone_no"],
                country="US",
                city="san francisco",
                state="california",
                address="1 Market Street",
                pincode="94105",
                current_location=point,
                location_permission_granted=point is not None,
                last_location_update=now if point is not None else None,
                user_type=account["user_type"],
            )
            db.session.add(user)
            db.session.flush()
            created_users += 1
        users[account["user_type"]] = user

    merchant = users[UserType.PARKING_MERCHANT]
    lot_specs = (
        {
            "location_name": "ParkEase Market Square Garage",
            "price": Decimal("8.50"),
            "city": "san francisco",
            "state": "california",
            "address": "1 Market Street",
            "pincode": "94105",
            "latitude": 37.7895,
            "longitude": -122.4057,
            "floors": ((-1, 8), (0, 10), (1, 8)),
        },
        {
            "location_name": "ParkEase Waterfront Garage",
            "price": Decimal("6.75"),
            "city": "san francisco",
            "state": "california",
            "address": "100 The Embarcadero",
            "pincode": "94105",
            "latitude": 37.7998,
            "longitude": -122.3984,
            "floors": ((0, 8), (1, 6)),
        },
    )

    created_lots = 0
    created_floors = 0
    created_spots = 0
    seeded_lots = []
    for spec in lot_specs:
        lot = ParkingLot.query.filter_by(
            user_id=merchant.id,
            location_name=spec["location_name"],
        ).first()
        if not lot:
            lot = ParkingLot(
                location_name=spec["location_name"],
                price=spec["price"],
                country="US",
                city=spec["city"],
                state=spec["state"],
                address=spec["address"],
                pincode=spec["pincode"],
                location_coordinates=WKTElement(
                    f"POINT({spec['longitude']} {spec['latitude']})",
                    srid=4326,
                ),
                user_id=merchant.id,
                available=AvailableStatus.ACTIVE,
            )
            db.session.add(lot)
            db.session.flush()
            created_lots += 1

        seeded_lots.append(lot)
        for floor_number, spot_count in spec["floors"]:
            floor = Floor.query.filter_by(
                parking_lot_id=lot.id,
                floor_id=floor_number,
            ).first()
            if not floor:
                floor = Floor(
                    parking_lot_id=lot.id,
                    floor_id=floor_number,
                    available=AvailableStatus.ACTIVE,
                )
                db.session.add(floor)
                db.session.flush()
                created_floors += 1

            existing_spot_ids = {
                row[0]
                for row in db.session.query(ParkingSpot.spot_id)
                .filter_by(floor_id=floor.id)
                .all()
            }
            for spot_number in range(1, spot_count + 1):
                if spot_number not in existing_spot_ids:
                    db.session.add(
                        ParkingSpot(
                            floor_id=floor.id,
                            spot_id=spot_number,
                            status=BookingStatus.SPOT_AVAILABLE,
                            available=AvailableStatus.ACTIVE,
                        )
                    )
                    created_spots += 1

    db.session.flush()

    demo_user = users[UserType.PARKING_USER]
    lot_ids = [lot.id for lot in seeded_lots]
    active_booking = ParkingBooking.query.filter_by(
        user_id=demo_user.id,
        status=BookingStatus.BOOKING_ACTIVE,
    ).first()
    created_bookings = 0

    if not active_booking:
        active_spot = (
            ParkingSpot.query.join(Floor)
            .filter(
                Floor.parking_lot_id.in_(lot_ids),
                ParkingSpot.available == AvailableStatus.ACTIVE,
                ParkingSpot.status == BookingStatus.SPOT_AVAILABLE,
            )
            .order_by(ParkingSpot.id)
            .first()
        )
        if not active_spot:
            raise click.ClickException("No available demo space for an active booking.")
        active_spot.status = BookingStatus.SPOT_BOOKED
        db.session.add(
            ParkingBooking(
                spot_id=active_spot.id,
                user_id=demo_user.id,
                parking_timestamp=now - timedelta(minutes=10),
                leaving_timestamp=now + timedelta(hours=2),
                parking_timezone="America/Los_Angeles",
                cost_per_unit=Decimal("8.50"),
                status=BookingStatus.BOOKING_ACTIVE,
                currency="USD",
                exchange_rate=Decimal("1.0000"),
            )
        )
        created_bookings += 1

    completed_booking = ParkingBooking.query.filter_by(
        user_id=demo_user.id,
        status=BookingStatus.BOOKING_COMPLETED,
    ).first()
    if not completed_booking:
        completed_spot = (
            ParkingSpot.query.join(Floor)
            .filter(
                Floor.parking_lot_id.in_(lot_ids),
                ParkingSpot.available == AvailableStatus.ACTIVE,
                ParkingSpot.status == BookingStatus.SPOT_AVAILABLE,
            )
            .order_by(ParkingSpot.id.desc())
            .first()
        )
        if not completed_spot:
            raise click.ClickException("No available demo space for a completed booking.")
        finished_at = now - timedelta(days=3)
        db.session.add(
            ParkingBooking(
                spot_id=completed_spot.id,
                user_id=demo_user.id,
                parking_timestamp=finished_at - timedelta(hours=2),
                leaving_timestamp=finished_at,
                parking_timezone="America/Los_Angeles",
                cost_per_unit=Decimal("6.75"),
                status=BookingStatus.BOOKING_COMPLETED,
                currency="USD",
                exchange_rate=Decimal("1.0000"),
            )
        )
        created_bookings += 1

    db.session.commit()
    click.echo(
        "Demo seed complete: "
        f"{created_users} users, {created_lots} locations, "
        f"{created_floors} floors, {created_spots} spaces, "
        f"{created_bookings} bookings added."
    )
    click.echo("Sign-in emails: demo.user@parkease.test and demo.merchant@parkease.test")
    click.echo("Both demo accounts use the password supplied to this command.")