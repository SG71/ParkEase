from marshmallow import Schema, fields
from schemas.outputuserdata import User

class Spot(Schema):
    id = fields.Int()
    spot_id = fields.Int()
    spot = fields.Method("get_full_spot_id")
    status = available = fields.Function(lambda obj: obj.status.name if obj.status else None)
    available = fields.Function(lambda obj: obj.available.name if obj.available else None)

    def get_full_spot_id(self, obj):
        return obj.full_spot_id

class Floor(Schema):

    id = fields.Int()
    label = fields.Method("get_label")
    total_spot_count = fields.Method("get_total_spot_count")
    floor_id = fields.Int()
    available = fields.Function(lambda obj: obj.available.name if obj.available else None)
    spots = fields.List(fields.Nested(Spot))

    def get_label(self, obj):
        return obj.label 

    def get_total_spot_count(self, obj):
        return obj.total_spot_count

class Lot(Schema):
    id = fields.Int()
    location_name = fields.Str()
    price = fields.Float()
    country = fields.Str()
    state = fields.Str()
    city = fields.Str()
    address = fields.Method("get_full_address")
    available = fields.Function(lambda obj: obj.available.name if obj.available else None)
    floors = fields.List(fields.Nested(Floor))
    owner = fields.Nested(User)

    def get_full_address(self, obj):
        return obj.full_address



