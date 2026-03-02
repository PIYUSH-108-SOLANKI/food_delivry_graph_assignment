import graphene


class MenuItemType(graphene.ObjectType):
    id          = graphene.String()
    name        = graphene.String()
    description = graphene.String()
    price       = graphene.Float()
    available   = graphene.Boolean()
    restaurant_id = graphene.String()  # expose the restaurant's ID
