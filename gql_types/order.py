import graphene


class OrderType(graphene.ObjectType):
    id         = graphene.String()
    status     = graphene.String()
    total      = graphene.Float()
    created_at = graphene.String()
    restaurant = graphene.Field("gql_types.restaurant.RestaurantType")
    customer   = graphene.Field("gql_types.customer.CustomerType")
    items      = graphene.List("gql_types.order_item.OrderItemType")

    def resolve_restaurant(root, info):
        from gql_types.restaurant import RestaurantType
        r = root._restaurant_doc
        if r is None:
            return None
        return RestaurantType(
            id           = str(r.id),
            name         = r.name,
            cuisine      = r.cuisine,
            address      = r.address,
            rating       = r.rating,
            delivery_fee = r.delivery_fee
        )

    def resolve_customer(root, info):
        from gql_types.customer import CustomerType
        c = root._customer_doc
        if c is None:
            return None
        return CustomerType(
            id      = str(c.id),
            name    = c.name,
            email   = c.email,
            address = c.address,
            phone   = c.phone
        )

    def resolve_items(root, info):
        from gql_types.order_item import OrderItemType
        items = root._items_docs or []
        result = []
        for oi in items:
            obj = OrderItemType(
                id       = str(oi.id),
                quantity = oi.quantity,
                price    = oi.price
            )
            obj._menu_item_doc = oi.menu_item
            result.append(obj)
        return result
