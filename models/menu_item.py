import mongoengine
from models.restaurant import Restaurant


class MenuItem(mongoengine.Document):
    meta = {"collection": "menu_items"}

    # ReferenceField = links this item to a Restaurant document
    # (like a Foreign Key in SQL)
    restaurant = mongoengine.ReferenceField(Restaurant, required=True)

    name        = mongoengine.StringField(required=True)
    description = mongoengine.StringField(default="")
    price       = mongoengine.FloatField(required=True)
    available   = mongoengine.BooleanField(default=True)
