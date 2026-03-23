from marshmallow import Schema, fields, validates, ValidationError
from models import AvailableStatus

class FloorSchema(Schema):

    id = fields.Int(dump_only=True)

    label = fields.Method("get_label", dump_only=True)
    total_spot_count = fields.Method("get_total_spot_count", dump_only=True)

    floor_id = fields.Int(required=True)
    total_spots = fields.Int(required=True)

    available = fields.Str(load_default="ACTIVE")

    @validates("floor_id")
    def validate_floor_id(self, value):
        if not isinstance(value, int):
            raise ValidationError("Floor ID must be an integer")

        if value < -10:
            raise ValidationError("Too many basement levels")

        if value > 50:
            raise ValidationError("Too many floors")

    @validates("total_spots")
    def validate_total_spots(self, value):
        if value <= 0:
            raise ValidationError("Total spots must be greater than 0")

        if value > 1000:
            raise ValidationError("Too many spots for a single floor")

    @validates("available")
    def validate_available(self, value):
        if value not in [e.value for e in AvailableStatus]:
            raise ValidationError(
                f"Invalid availability. Must be {[e.value for e in AvailableStatus]}"
            )

    def get_label(self, obj):
        return obj.label

    def get_total_spot_count(self, obj):
        return obj.total_spot_count