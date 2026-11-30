from marshmallow import (
    Schema,
    fields,
    validates,
    validates_schema,
    ValidationError,
    post_load,
)
from email_validator import validate_email, EmailNotValidError
from zxcvbn import zxcvbn
import re
import pycountry
import phonenumbers
from phonenumbers import NumberParseException

from models import UserType, User
from filehandling import postal_patterns


class UserSchema(Schema):

    id = fields.Int(dump_only=True)

    name = fields.Str(required=True)
    email = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True)
    phone_no = fields.Str(required=True)

    country = fields.Str(required=True)
    state = fields.Str(required=True)
    city = fields.Str(required=True)
    address = fields.Str(required=True)
    pincode = fields.Str(required=True)

    user_type = fields.Str(required=True)

    location_permission_granted = fields.Boolean(load_default=None)
    latitude = fields.Float(allow_none=True)
    longitude = fields.Float(allow_none=True)

    @validates("name")
    def validate_name(self, value, **kwargs):
        if not re.match(r"^[a-zA-Z\s\-']{2,100}$", value):
            raise ValidationError(
                "Name must contain only letters, spaces, hyphens, or apostrophes"
            )

    @validates("email")
    def validate_email_field(self, value, **kwargs):
        try:
            validate_email(value)

        except EmailNotValidError as e:
            raise ValidationError(str(e))

    @validates("state")
    def validate_state(self, value, **kwargs):
        if not re.match(r"^[a-zA-Z\s\-']+$", value):
            raise ValidationError("Invalid state format")

    @validates("city")
    def validate_city(self, value, **kwargs):
        if not re.match(r"^[a-zA-Z\s\-']+$", value):
            raise ValidationError("Invalid city format")

    @validates("country")
    def validate_country(self, value, **kwargs):
        try:
            pycountry.countries.search_fuzzy(value)

        except LookupError:
            raise ValidationError("Invalid country name")

    @validates("password")
    def validate_password(self, value, **kwargs):

        if len(value) < 6:
            raise ValidationError(
                "Password must be at least 6 characters"
            )

        result = zxcvbn(value)

        if result["score"] < 3:
            raise ValidationError({
                "message": "Password is too weak",
                "suggestions": result["feedback"].get(
                    "suggestions", []
                ),
                "warning": result["feedback"].get(
                    "warning", ""
                ),
            })

    @validates("user_type")
    def validate_user_type(self, value, **kwargs):

        if value not in ["U", "M"]:
            raise ValidationError(
                "Invalid user type. Must be one of: ['U', 'M']"
            )

    @validates_schema
    def validate_country_related_fields(
        self,
        data,
        **kwargs,
    ):
        country_name = data.get("country")
        phone_no = data.get("phone_no")
        pincode = data.get("pincode")

        if not country_name:
            return

        try:
            country = pycountry.countries.search_fuzzy(
                country_name
            )[0]

            country_code = country.alpha_2

        except LookupError:
            raise ValidationError({
                "country": "Invalid country name"
            })
        
        if phone_no:

            try:
                parsed_number = phonenumbers.parse(
                    phone_no,
                    country_code,
                )

                if not phonenumbers.is_valid_number(
                    parsed_number
                ):
                    raise ValidationError({
                        "phone_no": (
                            "Invalid phone number "
                            "for selected country"
                        )
                    })

            except NumberParseException:
                raise ValidationError({
                    "phone_no": "Invalid phone number format"
                })
            
        if pincode:

            pattern = postal_patterns.get(country_code)

            if pattern and not re.match(pattern, pincode):
                raise ValidationError({
                    "pincode": (
                        "Invalid postal code "
                        "for selected country"
                    )
                })

    @validates_schema
    def validate_location_logic(
        self,
        data,
        **kwargs,
    ):
        permission = data.get(
            "location_permission_granted"
        )

        lat = data.get("latitude")
        lng = data.get("longitude")

        if permission is True:

            if lat is None or lng is None:
                raise ValidationError({
                    "location": (
                        "Latitude and longitude "
                        "required when permission "
                        "is granted"
                    )
                })

            if not (-90 <= lat <= 90):
                raise ValidationError({
                    "latitude": "Invalid latitude range"
                })

            if not (-180 <= lng <= 180):
                raise ValidationError({
                    "longitude": "Invalid longitude range"
                })

    @post_load
    def create_user(self, data, **kwargs):

        latitude = data.pop("latitude", None)
        longitude = data.pop("longitude", None)

        if data["user_type"] == "U":
            data["user_type"] = UserType.PARKING_USER

        else:
            data["user_type"] = UserType.PARKING_MERCHANT

        country_obj = pycountry.countries.search_fuzzy(
            data["country"]
        )[0]

        data["country"] = country_obj.alpha_2
        data["state"] = data["state"].lower()
        data["city"] = data["city"].lower()

        return User(**data)