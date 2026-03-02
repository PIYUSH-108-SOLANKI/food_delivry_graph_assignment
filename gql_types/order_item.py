import graphene


class OrderItemType(graphene.ObjectType):
    id          = graphene.String()
    quantity    = graphene.Int()
    price       = graphene.Float()
    menu_item   = graphene.Field("gql_types.menu_item.MenuItemType")

    def resolve_menu_item(root, info):
        from gql_types.menu_item import MenuItemType
        m = root._menu_item_doc
        if m is None:
            return None
        return MenuItemType(
            id          = str(m.id),
            name        = m.name,
            description = m.description,
            price       = m.price,
            available   = m.available,
            restaurant_id = str(m.restaurant.id)
        )
