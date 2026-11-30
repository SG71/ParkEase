from marshmallow import Schema, fields, validates, ValidationError, post_load
import pycountry
import re


class LotFilterSchema(Schema):
    country = fields.Str(required=True)
    state = fields.Str()
    city = fields.Str()

    @validates("country")
    def validate_country(self, value, **kwargs):
        try:
            pycountry.countries.search_fuzzy(value)
        except LookupError:
            raise ValidationError("Invalid country")

    @validates("state")
    def validate_state(self, value, **kwargs):
        if value and not re.match(r"^[a-zA-Z\s\-']+$", value):
            raise ValidationError("Invalid state")

    @validates("city")
    def validate_city(self, value, **kwargs):
        if value and not re.match(r"^[a-zA-Z\s\-']+$", value):
            raise ValidationError("Invalid city")

    @post_load
    def add_country_code(self, data, **kwargs):
        country = pycountry.countries.search_fuzzy(data["country"])[0]
        data["country_code"] = country.alpha_2
        return data