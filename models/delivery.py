import mongoengine
from models.order import Order
from models.delivery_person import DeliveryPerson


class Delivery(mongoengine.Document):
    meta = {"collection": "deliveries"}

    order           = mongoengine.ReferenceField(Order, required=True, unique=True)
    delivery_person = mongoengine.ReferenceField(DeliveryPerson, required=True)
    pickup_time     = mongoengine.DateTimeField()
    delivery_time   = mongoengine.DateTimeField()
    # status: assigned → picked_up → on_the_way → delivered
    status          = mongoengine.StringField(default="assigned")
