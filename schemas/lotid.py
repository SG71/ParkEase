from marshmallow import Schema, fields, validates, ValidationError

class LotID(Schema):
    lot_id = fields.Int(required=True)

    @validates('lot_id')
    def validate_lot_id(self, value, **kwargs):

        if value <= 0:
            raise ValidationError("Only positive lot IDs allowed")