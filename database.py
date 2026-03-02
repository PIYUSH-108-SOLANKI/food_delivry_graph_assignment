import mongoengine

def connect_db():
    mongoengine.connect(
        db="food_delivery",     
        host="localhost",      
        port=27017              
    )