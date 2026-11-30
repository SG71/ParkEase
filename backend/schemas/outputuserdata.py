from marshmallow import Schema, fields

class User(Schema):
    id = fields.Int()
    name = fields.Str()
    email = fields.Email()
    phone_no = fields.Str()
    user_type = fields.Function(lambda obj: obj.user_type.name if obj.user_type else None)
    country = fields.Str()
    state = fields.Str()
    city = fields.Str()
    address = fields.Str()
    pincode = fields.Str()