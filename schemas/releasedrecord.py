from marshmallow import Schema, fields

class CompletedBooking(Schema):
    user_id = fields.Int()
    full_spot_id = fields.String(attribute="spot.full_spot_id")  
    parking_timestamp = fields.String(attribute='get_local_parking_timestamp')
    leaving_timestamp = fields.String(attribute='get_local_leaving_timestamp', allow_none=True)
    parking_timezone = fields.Str()
    cost_per_unit = fields.Decimal(as_string=True)
    total_cost = fields.Decimal(attribute='get_total_cost', as_string=True, allow_none=True)
    total_hour = fields.Float(attribute='get_total_hour', allow_none=True)
    lot_name = fields.Method(attribute='get_lot_name')
    currency = fields.String()
    exchange_rate = fields.Decimal(as_string=True)
    base_currency = fields.String(attribute='get_lot_currency')