import mongoengine


class Restaurant(mongoengine.Document):

    meta = {"collection": "restaurants"}

    # Fields (equivalent to columns in SQL)
    name         = mongoengine.StringField(required=True)   
    cuisine      = mongoengine.StringField(required=True)  
    address      = mongoengine.StringField(required=True)
    rating       = mongoengine.FloatField(default=0.0)      
    delivery_fee = mongoengine.FloatField(default=0.0)    
