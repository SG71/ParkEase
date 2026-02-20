from marshmallow import Schema, fields

class UserData(Schema):
    id = fields.Int()
    name = fields.Str()
    email = fields.Str() 
    phone_no = fields.Str()
    country = fields.Str()
    state = fields.Str()
    city = fields.Str()
    address = fields.Str()
    pincode = fields.Str() 