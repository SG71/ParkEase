from marshmallow import Schema, fields, validates, ValidationError
from datetime import datetime

class ExtendBookingSchema(Schema):
    lot_id = fields.Int(required=True)
    floor_id = fields.Int(required=True)
    spot_id = fields.Int(required=True)

    new_leaving_timestamp = fields.DateTime(required=True)

    @validates("lot_id")
    def validate_lot(self, value, **kwargs):
        if value <= 0:
            raise ValidationError("Invalid lot_id")

    @validates("floor_id")
    def validate_floor(self, value, **kwargs):
        if value < -10 or value > 50:
            raise ValidationError("Invalid floor_id")

    @validates("spot_id")
    def validate_spot(self, value, **kwargs):
        if value <= 0:
            raise ValidationError("Invalid spot_id")

    @validates("new_leaving_timestamp")
    def validate_time(self, value, **kwargs):
        if value <= datetime.now(value.tzinfo):
            raise ValidationError("New leaving time must be in future")