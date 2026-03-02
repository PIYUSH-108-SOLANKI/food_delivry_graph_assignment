import mongoengine


class DeliveryPerson(mongoengine.Document):
    meta = {"collection": "delivery_persons"}

    name         = mongoengine.StringField(required=True)
    phone        = mongoengine.StringField(required=True)
    vehicle_type = mongoengine.StringField(required=True)   # e.g. "bike", "car", "scooter"
    available    = mongoengine.BooleanField(default=True)
