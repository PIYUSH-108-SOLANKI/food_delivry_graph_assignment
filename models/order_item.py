import mongoengine
from models.order import Order
from models.menu_item import MenuItem


class OrderItem(mongoengine.Document):
    meta = {"collection": "order_items"}

    order     = mongoengine.ReferenceField(Order, required=True)
    menu_item = mongoengine.ReferenceField(MenuItem, required=True)
    quantity  = mongoengine.IntField(required=True, min_value=1)
    price     = mongoengine.FloatField(required=True)   # snapshot price at time of order
