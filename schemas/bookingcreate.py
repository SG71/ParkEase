from marshmallow import Schema, fields, validates, ValidationError, validates_schema
from zoneinfo import ZoneInfo

class BookingCreateSchema(Schema):
    lot_id = fields.Int(required=True)
    floor_id = fields.Int(required=True)
    spot_id = fields.Int(required=True)

    timezone = fields.Str(load_default="UTC")

    parking_timestamp = fields.DateTime(required=False)
    leaving_timestamp = fields.DateTime(required=False)

    @validates("lot_id")
    def validate_lot_id(self, value, **kwargs):
        if value <= 0:
            raise ValidationError("Invalid lot_id")

    @validates("floor_id")
    def validate_floor_id(self, value, **kwargs):
        if value < -10 or value > 50:
            raise ValidationError("Invalid floor_id")

    @validates("spot_id")
    def validate_spot_id(self, value, **kwargs):
        if value <= 0:
            raise ValidationError("Invalid spot_id")

    @validates("timezone")
    def validate_timezone(self, value, **kwargs):
        try:
            ZoneInfo(value)
        except Exception:
            raise ValidationError("Invalid timezone")

    @validates_schema
    def validate_timestamps(self, data, **kwargs):
        pt = data.get("parking_timestamp")
        lt = data.get("leaving_timestamp")

        if pt and lt and lt <= pt:
            raise ValidationError(
                {"leaving_timestamp": "Must be after parking_timestamp"}
            )