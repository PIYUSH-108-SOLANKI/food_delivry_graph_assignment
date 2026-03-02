import graphene


class DeliveryPersonType(graphene.ObjectType):
    id           = graphene.String()
    name         = graphene.String()
    phone        = graphene.String()
    vehicle_type = graphene.String()
    available    = graphene.Boolean()
