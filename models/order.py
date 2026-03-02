import mongoengine
from models.customer import Customer
from models.restaurant import Restaurant


class Order(mongoengine.Document):
    meta = {"collection": "orders"}

    customer    = mongoengine.ReferenceField(Customer, required=True)
    restaurant  = mongoengine.ReferenceField(Restaurant, required=True)
    # status: pending → preparing → picked_up → on_the_way → delivered
    status      = mongoengine.StringField(default="pending")
    total       = mongoengine.FloatField(default=0.0)
    created_at  = mongoengine.DateTimeField()

    def save(self, *args, **kwargs):
        import datetime
        if not self.created_at:
            self.created_at = datetime.datetime.utcnow()
        super().save(*args, **kwargs)
