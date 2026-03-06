from marshmallow import Schema, fields

class ActiveBooking(Schema):
    user_id = fields.Int()
    full_spot_id = fields.String(attribute="spot.full_spot_id")  
    parking_timestamp = fields.String(attribute='get_local_parking_timestamp')
    parking_timezone = fields.Str()
    cost_per_unit = fields.Decimal(as_string=True)
    lot_name = fields.Method(attribute='get_lot_name')
    currency = fields.String()
    exchange_rate = fields.Decimal(as_string=True)
    base_currency = fields.String(attribute='get_lot_currency')