from marshmallow import Schema, fields, validates, ValidationError

class BookingSearchSchema(Schema):
    radius_km = fields.Float(load_default=5.0)

    @validates("radius_km")
    def validate_radius(self, value, **kwargs):
        if value <= 0 or value > 50:
            raise ValidationError("radius_km must be > 0 and <= 50")