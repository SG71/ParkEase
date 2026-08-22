from marshmallow import Schema, fields, validates, ValidationError

class LotFloorSchema(Schema):
    lot_id = fields.Int(required=True)
    floor_id = fields.Int(required=True)

    @validates("lot_id")
    def validate_lot_id(self, value, **kwargs):
        if value <= 0:
            raise ValidationError("Invalid lot ID")

    @validates("floor_id")
    def validate_floor_id(self, value, **kwargs):
        if value < -10 or value > 50:
            raise ValidationError("Invalid floor number")