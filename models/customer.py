import mongoengine


class Customer(mongoengine.Document):
    meta = {"collection": "customers"}

    name    = mongoengine.StringField(required=True)
    email   = mongoengine.StringField(required=True, unique=True)
    address = mongoengine.StringField(required=True)
    phone   = mongoengine.StringField(required=True)
