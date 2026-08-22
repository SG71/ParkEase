from marshmallow import (
    Schema,
    fields,
    validates,
    ValidationError,
    post_load,
    validates_schema,
)
from geoalchemy2.elements import WKTElement
from models import (
    ParkingLot,
    Floor,
    ParkingSpot,
    AvailableStatus,
    db,
    BookingStatus,
)
import pycountry
import re
from filehandling import postal_patterns
from schemas.floorschema import FloorSchema


class LotSchema(Schema):
    id = fields.Int(dump_only=True)

    location_name = fields.Str(required=True)
    price = fields.Float(required=True)

    country = fields.Str(required=True)
    city = fields.Str(required=True)
    state = fields.Str(required=True)
    address = fields.Str(required=True)
    pincode = fields.Str(required=True)

    available = fields.Str(load_default="ACTIVE")

    floors = fields.List(fields.Nested(FloorSchema), required=True)

    latitude = fields.Float(required=True)
    longitude = fields.Float(required=True)

    @validates("price")
    def validate_price(self, value, **kwargs):
        if value < 0:
            raise ValidationError("Price cannot be negative")

    @validates("country")
    def validate_country(self, value, **kwargs):
        try:
            pycountry.countries.search_fuzzy(value)
        except Exception:
            raise ValidationError("Invalid country")

    @validates("state")
    def validate_state(self, value, **kwargs):
        if not re.match(r"^[a-zA-Z\s\-']+$", value):
            raise ValidationError("Invalid state")

    @validates("city")
    def validate_city(self, value, **kwargs):
        if not re.match(r"^[a-zA-Z\s\-']+$", value):
            raise ValidationError("Invalid city")

    @validates("pincode")
    def validate_pincode(self, value, **kwargs):
        country = self.context.get("country")

        if not country:
            raise ValidationError("Country required")

        country_code = pycountry.countries.search_fuzzy(country)[0].alpha_2
        pattern = postal_patterns.get(country_code)

        if pattern and not re.match(pattern, value):
            raise ValidationError("Invalid postal code")

    @validates("available")
    def validate_available(self, value, **kwargs):
        if value.upper() not in [e.value for e in AvailableStatus]:
            raise ValidationError("Invalid availability")

    @validates_schema
    def validate_schema(self, data, **kwargs):
        lat = data.get("latitude")
        lng = data.get("longitude")

        if lat is None or lng is None:
            raise ValidationError({"location": "Latitude and longitude required"})

        if not (-90 <= lat <= 90):
            raise ValidationError({"latitude": "Invalid latitude range"})

        if not (-180 <= lng <= 180):
            raise ValidationError({"longitude": "Invalid longitude range"})

        floors = data.get("floors", [])

        if not floors:
            raise ValidationError({"floors": "At least one floor required"})

        seen = set()

        for f in floors:
            fid = f.get("floor_id")

            if fid in seen:
                raise ValidationError({"floors": [f"Duplicate floor_id: {fid}"]})

            seen.add(fid)

            if f.get("total_spots", 0) <= 0:
                raise ValidationError({"floors": "total_spots must be > 0"})

    @post_load
    def create_lot(self, data, **kwargs):
        lat = data.pop("latitude")
        lng = data.pop("longitude")
        floors_data = data.pop("floors")

        data["available"] = AvailableStatus(data["available"].upper())

        country_ = pycountry.countries.search_fuzzy(data["country"])[0]
        data["country"] = country_.alpha_2
        data["state"] = data["state"].lower()
        data["city"] = data["city"].lower()

        point = WKTElement(f"POINT({lng} {lat})", srid=4326)

        lot = ParkingLot(
            **data,
            location_coordinates=point,
        )

        all_spots = []

        for floor_data in floors_data:
            total_spots = floor_data.pop("total_spots")

            floor_data["available"] = AvailableStatus(
                floor_data.get("available", "ACTIVE").upper()
            )

            floor = Floor(**floor_data)
            lot.floors.append(floor)

            for i in range(1, total_spots + 1):
                spot = ParkingSpot(
                    spot_id=i,
                    floor=floor,
                    status=BookingStatus.SPOT_AVAILABLE,
                    available=AvailableStatus.ACTIVE,
                )
                all_spots.append(spot)

        db.session.bulk_save_objects(all_spots)

        return lot