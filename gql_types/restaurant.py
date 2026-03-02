import graphene


class RestaurantType(graphene.ObjectType):
    # 'id' comes from MongoDB's default _id field (converted to string)
    id           = graphene.String()
    name         = graphene.String()
    cuisine      = graphene.String()
    address      = graphene.String()
    rating       = graphene.Float()
    delivery_fee = graphene.Float()
    menu_items   = graphene.List("gql_types.menu_item.MenuItemType")

    def resolve_menu_items(root, info):
        from models.restaurant import Restaurant
        from models.menu_item import MenuItem
        from gql_types.menu_item import MenuItemType

        # root._restaurant_id is set during construction to avoid extra queries
        rid = getattr(root, "_restaurant_id", None) or root.id
        if not rid:
            return []
        restaurant = Restaurant.objects(id=rid).first()
        if not restaurant:
            return []
        items = MenuItem.objects(restaurant=restaurant)
        return [
            MenuItemType(
                id            = str(m.id),
                name          = m.name,
                description   = m.description,
                price         = m.price,
                available     = m.available,
                restaurant_id = str(m.restaurant.id)
            )
            for m in items
        ]
