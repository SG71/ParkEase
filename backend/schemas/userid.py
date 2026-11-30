from marshmallow import Schema, fields, validates, ValidationError

class UserID(Schema):
    user_id = fields.Int(required=True)

    @validates('user_id')
    def validate_lot_id(self, value, **kwargs):

        if value <= 0:
            raise ValidationError("Only positive user IDs allowed")