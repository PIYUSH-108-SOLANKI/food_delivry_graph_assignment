import graphene


class CustomerType(graphene.ObjectType):
    id      = graphene.String()
    name    = graphene.String()
    email   = graphene.String()
    address = graphene.String()
    phone   = graphene.String()
