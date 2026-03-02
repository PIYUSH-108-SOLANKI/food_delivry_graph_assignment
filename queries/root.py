import graphene
from models.restaurant import Restaurant
from models.menu_item import MenuItem
from models.customer import Customer
from models.order import Order
from models.order_item import OrderItem
from models.delivery_person import DeliveryPerson
from models.delivery import Delivery
from gql_types.restaurant import RestaurantType
from gql_types.menu_item import MenuItemType
from gql_types.customer import CustomerType
from gql_types.order import OrderType
from gql_types.delivery_person import DeliveryPersonType
from gql_types.delivery import DeliveryType


def _build_order_type(o):
    """Helper: build an OrderType object with embedded doc references."""
    order_items_docs = list(OrderItem.objects(order=o))
    obj = OrderType(
        id         = str(o.id),
        status     = o.status,
        total      = o.total,
        created_at = str(o.created_at) if o.created_at else None
    )
    obj._restaurant_doc = o.restaurant
    obj._customer_doc   = o.customer
    obj._items_docs     = order_items_docs
    return obj


class Query(graphene.ObjectType):

    # ── Restaurants ──────────────────────────────
    restaurants = graphene.List(RestaurantType)

    def resolve_restaurants(root, info):
        results = Restaurant.objects.all()
        return [
            RestaurantType(
                id           = str(r.id),
                name         = r.name,
                cuisine      = r.cuisine,
                address      = r.address,
                rating       = r.rating,
                delivery_fee = r.delivery_fee
            )
            for r in results
        ]

    # ── Menu Items ───────────────────────────────
    menu_items = graphene.List(MenuItemType, restaurant_id=graphene.String())

    def resolve_menu_items(root, info, restaurant_id=None):
        if restaurant_id:
            restaurant = Restaurant.objects(id=restaurant_id).first()
            results = MenuItem.objects(restaurant=restaurant)
        else:
            results = MenuItem.objects.all()

        return [
            MenuItemType(
                id            = str(m.id),
                name          = m.name,
                description   = m.description,
                price         = m.price,
                available     = m.available,
                restaurant_id = str(m.restaurant.id)
            )
            for m in results
        ]

    # ── Customers ─────────────────────────────────
    customers = graphene.List(CustomerType)

    def resolve_customers(root, info):
        results = Customer.objects.all()
        return [
            CustomerType(
                id      = str(c.id),
                name    = c.name,
                email   = c.email,
                address = c.address,
                phone   = c.phone
            )
            for c in results
        ]

    # ── Orders (with optional status filter) ──────
    orders = graphene.List(OrderType, status=graphene.String())

    def resolve_orders(root, info, status=None):
        if status:
            results = Order.objects(status=status)
        else:
            results = Order.objects.all()
        return [_build_order_type(o) for o in results]

    # ── Single Order ──────────────────────────────
    order = graphene.Field(OrderType, id=graphene.String(required=True))

    def resolve_order(root, info, id):
        o = Order.objects(id=id).first()
        if not o:
            raise Exception("Order not found")
        return _build_order_type(o)

    # ── Delivery Persons ──────────────────────────
    delivery_persons = graphene.List(DeliveryPersonType, available=graphene.Boolean())

    def resolve_delivery_persons(root, info, available=None):
        if available is not None:
            results = DeliveryPerson.objects(available=available)
        else:
            results = DeliveryPerson.objects.all()
        return [
            DeliveryPersonType(
                id           = str(dp.id),
                name         = dp.name,
                phone        = dp.phone,
                vehicle_type = dp.vehicle_type,
                available    = dp.available
            )
            for dp in results
        ]

    # ── Delivery by Order ID ──────────────────────
    delivery = graphene.Field(DeliveryType, order_id=graphene.String(required=True))

    def resolve_delivery(root, info, order_id):
        order = Order.objects(id=order_id).first()
        if not order:
            raise Exception("Order not found")
        d = Delivery.objects(order=order).first()
        if not d:
            raise Exception("No delivery found for this order")
        obj = DeliveryType(
            id            = str(d.id),
            status        = d.status,
            order_id      = str(d.order.id),
            pickup_time   = str(d.pickup_time) if d.pickup_time else None,
            delivery_time = str(d.delivery_time) if d.delivery_time else None
        )
        obj._delivery_person_doc = d.delivery_person
        return obj
