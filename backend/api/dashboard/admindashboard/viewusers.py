from flask_restful import Resource
from models import User, UserType
from schemas import User as UserOutput
from rolecheck.role_required import role_required
from extensions import redis_client
import json

class AllUsers(Resource):

    schema = UserOutput(many=True)

    @role_required(UserType.ADMIN)
    def get(self):

        cache_key = "all_users"
        cached_data = redis_client.get(cache_key)

        if cached_data:
            
            user_details = json.loads(cached_data)
        else:
            
            records = User.query.all()
            user_details = self.schema.dump(records)

            redis_client.setex(cache_key, 120, json.dumps(user_details))

        return {
            "message": "Admin Login Approved",
            "user_details": user_details
        }, 200