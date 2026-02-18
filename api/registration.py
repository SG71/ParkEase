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
import csv

postal_patterns = {}

with open('international_postal_regex.csv', newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        iso = row['ISO'].strip()
        regex = row['Regex'].strip()
        if regex:  # skip empty entries (countries w/o postal codes)
            # ensure the pattern matches the full string
            postal_patterns[iso] = r'^' + regex + r'$'

class Registration(Resource):
    def post(self):
        data = request.get_json()

        if not data:
            return {"message": "Missing JSON data"}, 400

        # Removing spaces from user data
        name = data.get('name', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        phone_no = data.get('phone_no', '').strip()
        country = data.get('country', '').strip()
        state = data.get('state', '').strip()
        city = data.get('city', '').strip()
        address = data.get('address', '').strip()
        pincode = data.get('pincode', '').strip()

        # Checking if any data is missing
        if not all([name, email, password, phone_no, state, city, address, pincode]):
            return {"message": "All fields are required"}, 400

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
            user = User(
                name=name,
                email=email,
                password=generate_password_hash(password, method='pbkdf2:sha256'),
                phone_no=formatted_number,
                country=country_code,
                address=address,
                pincode=pincode,
                state=state,
                city=city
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


        access_token = create_access_token(identity=str(user.id), additional_claims={"role": "user"})
        refresh_token = create_refresh_token(identity=str(user.id), additional_claims={"role": "user"})


        return {
            "message": "Registration successful",
            "access_token": access_token,
            "refresh_token": refresh_token
        }, 201
    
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

