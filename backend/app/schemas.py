from marshmallow import Schema, fields, validates, validates_schema, ValidationError
from app.utils import parse_usn, extract_result_code

class USNRangeSchema(Schema):
    start_usn = fields.Str(required=True)
    end_usn = fields.Str(required=True)

    lateral_start_usn = fields.Str(load_default=None)
    lateral_end_usn = fields.Str(load_default=None)

    @validates_schema
    def validate_range(self, data, **kwargs):
        start = parse_usn(data.get("start_usn", ""))
        end = parse_usn(data.get("end_usn", ""))

        if not start: raise ValidationError("Invalid start USN format")
        if not end: raise ValidationError("Invalid end USN format")

        if data["lateral_start_usn"] and data["lateral_end_usn"]:
            lat_start = parse_usn(data["lateral_start_usn"])
            lat_end = parse_usn(data["lateral_end_usn"])

            if not lat_start: raise ValidationError("Invalid lateral start USN format")
            if not lat_end: raise ValidationError("Invalid lateral end USN format")

            if lat_start["branch"] != lat_end["branch"]:
                raise ValidationError("Start and lat_end USN branch mismatch")
            if lat_start["batch"] != lat_end["batch"]:
                raise ValidationError("Start and lat_end USN batch year mismatch")
            if int(lat_start["roll_no"]) > int(lat_end["roll_no"]):
                raise ValidationError("Start USN cannot be greater than lat_end USN")

        elif data["lateral_start_usn"] ^ data["lateral_end_usn"]:
            raise ValidationError("Only one of Start and End Lateral USN is Provided.")

        if start["branch"] != end["branch"]:
            raise ValidationError("Start and end USN branch mismatch")
        if start["batch"] != end["batch"]:
            raise ValidationError("Start and end USN batch year mismatch")
        if int(start["roll_no"]) > int(end["roll_no"]):
            raise ValidationError("Start USN cannot be greater than end USN")


class PaginatedUSNRangeSchema(USNRangeSchema):
    page = fields.Int(load_default=1)
    per_page = fields.Int(load_default=20)

class ScrapeStudentSchema(Schema):
    usn = fields.Str(required=True)
    branch = fields.Str(required=True)
    batch = fields.Int(required=True)
    result_link = fields.Str(required=True)

    @validates("usn")
    def validate_usn(self, value):
        if not parse_usn(value):
            raise ValidationError("Invalid USN format")

    @validates("result_link")
    def validate_result_link(self, value):
        if not extract_result_code(value):
            raise ValidationError("Invalid VTU results URL")

    @validates_schema
    def validate_cross_fields(self, data, **kwargs):
        parsed = parse_usn(data.get("usn", ""))
        if not parsed:
            return
        if parsed["branch"] != data.get("branch", "").upper():
            raise ValidationError(
                f"Branch mismatch: USN indicates {parsed['branch']} but {data['branch']} was provided")
        if parsed["batch"] != data.get("batch"):
            raise ValidationError(
                f"Batch mismatch: USN indicates {parsed['batch']} but {data['batch']} was provided")

class ScrapeBatchSchema(USNRangeSchema):
    result_link = fields.Str(required=True)
    semester = fields.Int(required=True)
    scheme_year = fields.Int(required=True)

    @validates("result_link")
    def validate_result_link(self, value):
        if not extract_result_code(value):
            raise ValidationError("Invalid VTU results URL")

class SubjectCreditsSchema(Schema):
    credits = fields.List(fields.Dict(keys=fields.Str(), values=fields.Int()), required=True)

class StudentRangeSchema(USNRangeSchema):
    pass  # inherits everything from USNRangeSchema

class StudentBranchSchema(Schema):
    page = fields.Int(load_default=1)
    per_page = fields.Int(load_default=20)


class RegisterSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(required=True)
    name = fields.Str(required=True)


class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(required=True)


class OAuthLoginSchema(Schema):
    access_token = fields.Str(load_default=None)
    id_token = fields.Str(load_default=None)
    code = fields.Str(load_default=None)
    redirect_uri = fields.Str(load_default=None)

    @validates_schema
    def validate_tokens(self, data, **kwargs):
        if not data.get("access_token") and not data.get("id_token") and not data.get("code"):
            raise ValidationError("Either access_token, id_token, or code is required")
        if data.get("code") and not data.get("redirect_uri"):
            raise ValidationError("redirect_uri is required when using code")