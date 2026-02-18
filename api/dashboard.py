from flask_restful import Resource
from models import ParkingBooking
from flask_jwt_extended import get_jwt, jwt_required, get_jwt_identity
from zoneinfo import ZoneInfo

class AdminDashboard(Resource):
    @jwt_required()
    def post(self):
        claims = get_jwt()
        if claims.get("role") != "admin":
            return {"message" : "Only Admin Access"}, 403
        
        return {"message" : "Admin Login Approved"}, 200
    
class UserDashboard(Resource):
    @jwt_required()
    def get(self):
        claims = get_jwt()
        if claims.get("role") != "user":
            return {"message" : "Access denied: only users can view this dashboard"}, 403
        
        user_id = int(get_jwt_identity())

        actbookings = []
    
        actrows = ParkingBooking.query.filter_by(user_id=user_id, status='ACTIVE').order_by(ParkingBooking.parking_timestamp).all()

        for row in actrows:

            record_dict = {
                'id': row.id,
                'spot_id': row.spot_id,
                'user_id': row.user_id,
                'parking_timestamp': row.parking_timestamp.astimezone(ZoneInfo(row.parking_timezone)).strftime("%Y-%m-%d %H:%M:%S"),
                'cost_per_unit': row.cost_per_unit,
                'timezone': row.parking_timezone
            }

            actbookings.append(record_dict)

        return {"active_bookings" : actbookings}, 200
