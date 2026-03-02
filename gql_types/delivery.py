import graphene


class DeliveryType(graphene.ObjectType):
    id              = graphene.String()
    status          = graphene.String()
    pickup_time     = graphene.String()
    delivery_time   = graphene.String()
    delivery_person = graphene.Field("gql_types.delivery_person.DeliveryPersonType")
    order_id        = graphene.String()

    def resolve_delivery_person(root, info):
        from gql_types.delivery_person import DeliveryPersonType
        dp = root._delivery_person_doc
        if dp is None:
            return None
        return DeliveryPersonType(
            id           = str(dp.id),
            name         = dp.name,
            phone        = dp.phone,
            vehicle_type = dp.vehicle_type,
            available    = dp.available
        )
