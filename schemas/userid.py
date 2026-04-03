from marshmallow import Schema, fields, validates, ValidationError

class UserID(Schema):
    user_id = fields.Int(required=True)

    @validates('lot_id')
    def validate_lot_id(self, value):

        if id <= 0:
            raise ValidationError("Only positive user IDs allowed")