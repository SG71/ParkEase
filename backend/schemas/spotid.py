from marshmallow import Schema, fields, validates, ValidationError

class SpotID(Schema):
    lot_id = fields.Int(required=True)

    @validates('spot_id')
    def validate_lot_id(self, value, **kwargs):

        if id <= 0:
            raise ValidationError("Only positive spot IDs allowed")