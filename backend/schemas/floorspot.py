from marshmallow import Schema, fields, validates, ValidationError

class FloorSpotSchema(Schema):
    floor_number = fields.Int(required=True)
    new_spots = fields.Int(required=True)

    @validates("floor_number")
    def validate_floor_number(self, value, **kwargs):
        if value < -10:
            raise ValidationError("Too many basement levels")

        if value > 50:
            raise ValidationError("Too many floors")

    @validates("new_spots")
    def validate_new_spots(self, value, **kwargs):
        if value <= 0:
            raise ValidationError("New spots must be greater than 0")

        if value > 1000:
            raise ValidationError("Too many spots to add at once")