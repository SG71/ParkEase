from marshmallow import Schema, fields, validates, ValidationError

class FloorID(Schema):
    floor_id = fields.Int(required=True)

    @validates("floor_id")
    def validate_floor_id(self, value, **kwargs):
        if value < -10 or value > 50:
            raise ValidationError("Invalid floor number")
