from email_validator import validate_email, EmailNotValidError
from sqlalchemy.exc import IntegrityError
from flask import request
from werkzeug.security import generate_password_hash
from models import db, User
from flask_restful import Resource
from flask_jwt_extended import create_access_token, create_refresh_token
from zxcvbn import zxcvbn
import phonenumbers
import pycountry
from phonenumbers import NumberParseException
import re
from filehandling import postal_patterns
from geoalchemy2.elements import WKTElement
from geopy.geocoders import Nominatim
from datetime import datetime
from zoneinfo import ZoneInfo
from models.user_type import UserType

geolocator = Nominatim(user_agent="my_flask_app")

class Registration(Resource):
    def post(self):
        data = request.get_json()

        if not data:
            return {"message": "Missing JSON data"}, 400

        # Removing spaces from user data
        name = data.get('name', '').strip().lower()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        phone_no = data.get('phone_no', '').strip()
        country = data.get('country', '').strip()
        state = data.get('state', '').strip().lower()
        city = data.get('city', '').strip().lower()
        address = data.get('address', '').strip().lower()
        pincode = data.get('pincode', '').strip()
        location_granted = data.get('location_permission', False)
        type = data.get('type')
        lat = data.get('latitude')
        lng = data.get('longitude')

        # Checking if any data is missing
        if not all([name, email, password, phone_no, state, city, address, pincode, type]):
            return {"message": "All fields are required"}, 400
        
        point_wkt = None
        
        if location_granted and lat and lng:
            point_wkt = WKTElement(f'POINT({lng} {lat})', srid=4326)
        else:
            try:
                search_query = f"{data.get('city')}, {data.get('state')}, {data.get('country')}"
                geo_res = geolocator.geocode(search_query)
                if geo_res:
                    point_wkt = WKTElement(f'POINT({geo_res.longitude} {geo_res.latitude})', srid=4326)
            except Exception as e:
                print(f"Fallback geocoding failed: {e}")

        # Minimum password length
        if len(password) < 6:
            return {"message": "Password must be at least 6 characters"}, 422
        
        """
        Score form 0-4 (0 : Worst , 4 : Best)
        Example zxcvbn result structure:

        {
            "password": "P@ssw0rd",        # The password analyzed
            "score": 2,                     # Overall password strength score (0-4)
                                            # 0 = very weak, 4 = very strong
            "guesses": 1500,                # Estimated number of guesses to crack password
            "guesses_log10": 3.176,         # log10 of guesses
            "sequence": [                   # List of match objects
                {
                    "pattern": "dictionary",        # Type of match
                    "i": 0,
                    "j": 7,
                    "token": "P@ssw0rd",
                    "matched_word": "password",
                    "rank": 2,
                    "dictionary_name": "passwords",
                    "reversed": False,
                    "l33t": True,
                    "sub": {"@":"a","0":"o"},
                    "sub_display": "@->a,0->o",
                    "base_guesses": 10,
                    "uppercase_variations": 1,
                    "l33t_variations": 4,
                    "guesses": 40,
                    "guesses_log10": 1.602
                }
            ],
            "calc_time": 3                   # Time taken to calculate (ms)
        }
        """
        result = zxcvbn(password)
        score = result['score']
        if score < 3:
            feedback = result['feedback']
            return {
                "message": "Password is too weak",
                "suggestions": feedback.get('suggestions', []),
                "warning": feedback.get('warning', "")
            }, 422
        
        # Phone number checking with country code
        try:
            country_ = pycountry.countries.search_fuzzy(country)[0]
            country_code = country_.alpha_2
        except LookupError:
            return {"message": "Invalid country name"}, 422

        try:
            parsed_number = phonenumbers.parse(phone_no, country_code)

            if not phonenumbers.is_valid_number(parsed_number):
                return {"message": "Invalid phone number for selected country"}, 422

            # Convert to E.164 format
            formatted_number = phonenumbers.format_number(
                parsed_number,
                phonenumbers.PhoneNumberFormat.E164
            )

        except NumberParseException:
            return {"message": "Invalid phone number format"}, 422
        

        # Pinocde Validation
        if not self.validate_postal_code(pincode, country):
            return {"message": "Invalid postal code for selected country"}, 422

        # Email Validation 
        try:
            valid = validate_email(email)
            email = valid.email  
        except EmailNotValidError as e:
            return {"message": str(e)}, 422


        if User.query.filter_by(email=email).first():
            return {"message": "Email already exists"}, 409

        if User.query.filter_by(phone_no=phone_no).first():
            return {"message": "Phone number already exists"}, 409

        try:
            user_type = UserType(type)
        except ValueError:
            return {"message": "Invalid user type"}, 422

        try:
            user = User(
                name=name,
                email=email,
                password=generate_password_hash(password, method='pbkdf2:sha256'),
                phone_no=formatted_number,
                country=country_code,
                address=address,
                pincode=pincode,
                state=state,
                city=city,
                current_location=point_wkt,
                location_permission_granted=location_granted,
                last_location_update=datetime.now(ZoneInfo("UTC")) if point_wkt else None,
                user_type=user_type.value
            )

            db.session.add(user)
            db.session.commit()

        except IntegrityError:
            db.session.rollback()
            return {"message": "Email or phone number already exists"}, 409

        except Exception as e:
            db.session.rollback()
            print(e)
            return {"message": "Something went wrong"}, 500


        access_token = create_access_token(identity=str(user.id), additional_claims={"role": user.user_type})
        refresh_token = create_refresh_token(identity=str(user.id), additional_claims={"role": user.user_type})


        return {
            "message": "Registration successful",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": {
                "id": user.id,
                "name": user.name,
                "role": user.user_type
            }
        }, 200
    
    @staticmethod
    def validate_postal_code(pincode, country_name):
        try:
            country = pycountry.countries.search_fuzzy(country_name)[0]
            country_code = country.alpha_2
        except LookupError:
            return False

        pattern = postal_patterns.get(country_code)
        if not pattern:
            return True

        return re.match(pattern, pincode) is not None

