from marshmallow import Schema, fields, validates, ValidationError
from schemas.floorschema import FloorSchema

class AddFloorSchema(Schema):
    lot_id = fields.Int(required=True)
    floor = fields.List(fields.Nested(FloorSchema), required=True)

    @validates("lot_id")
    def validate_lot_id(self, value, **kwargs):
        if value <= 0:
            raise ValidationError("Only positive lot IDs allowed")

    @validates("floor")
    def validates_floor_list(self, value, **kwargs):
        if not value:
            raise ValidationError("Floor data is required")

        seen = set()

        for f in value:
            floor_number = f.get("floor_number")

            if floor_number in seen:
                raise ValidationError(f"Duplicate floor number {floor_number}")

            seen.add(floor_number)