from marshmallow import Schema, fields

class ActiveBooking(Schema):
    id = fields.Int()
    user_id = fields.Int()
    lot_id = fields.Int(attribute="spot.floor.parking_lot.id")
    floor_id = fields.Int(attribute="spot.floor.id")
    floor_number = fields.Int(attribute="spot.floor.floor_id")
    spot_id = fields.Int(attribute="spot.id")
    full_spot_id = fields.String(attribute="spot.full_spot_id")  
    parking_timestamp = fields.String(attribute='get_local_parking_timestamp')
    leaving_timestamp = fields.String(attribute='get_local_leaving_timestamp', allow_none=True)
    parking_timezone = fields.Str()
    cost_per_unit = fields.Decimal(as_string=True)
    lot_name = fields.String(attribute="spot.floor.parking_lot.location_name")
    lot_address = fields.String(attribute="spot.floor.parking_lot.full_address")
    currency = fields.String()
    exchange_rate = fields.Decimal(as_string=True)
    base_currency = fields.String(attribute="get_lot_currency")