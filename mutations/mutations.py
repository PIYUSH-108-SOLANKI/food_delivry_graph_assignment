import graphene
import datetime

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
from gql_types.order_item import OrderItemType
from gql_types.delivery_person import DeliveryPersonType
from gql_types.delivery import DeliveryType


# ════════════════════════════════════════════════════
# RESTAURANT MUTATIONS
# ════════════════════════════════════════════════════

class CreateRestaurant(graphene.Mutation):

    class Arguments:
        name         = graphene.String(required=True)
        cuisine      = graphene.String(required=True)
        address      = graphene.String(required=True)
        rating       = graphene.Float()
        delivery_fee = graphene.Float()

    restaurant = graphene.Field(RestaurantType)

    def mutate(root, info, name, cuisine, address, rating=0.0, delivery_fee=0.0):
        new_restaurant = Restaurant(
            name         = name,
            cuisine      = cuisine,
            address      = address,
            rating       = rating,
            delivery_fee = delivery_fee
        )
        new_restaurant.save()
        return CreateRestaurant(
            restaurant = RestaurantType(
                id           = str(new_restaurant.id),
                name         = new_restaurant.name,
                cuisine      = new_restaurant.cuisine,
                address      = new_restaurant.address,
                rating       = new_restaurant.rating,
                delivery_fee = new_restaurant.delivery_fee
            )
        )


class UpdateRestaurant(graphene.Mutation):

    class Arguments:
        id           = graphene.String(required=True)
        rating       = graphene.Float()
        delivery_fee = graphene.Float()

    restaurant = graphene.Field(RestaurantType)

    def mutate(root, info, id, rating=None, delivery_fee=None):
        r = Restaurant.objects(id=id).first()
        if not r:
            raise Exception("Restaurant not found")
        if rating is not None:
            r.rating = rating
        if delivery_fee is not None:
            r.delivery_fee = delivery_fee
        r.save()
        return UpdateRestaurant(
            restaurant = RestaurantType(
                id           = str(r.id),
                name         = r.name,
                cuisine      = r.cuisine,
                address      = r.address,
                rating       = r.rating,
                delivery_fee = r.delivery_fee
            )
        )


class DeleteRestaurant(graphene.Mutation):

    class Arguments:
        id = graphene.String(required=True)

    success = graphene.Boolean()

    def mutate(root, info, id):
        r = Restaurant.objects(id=id).first()
        if not r:
            raise Exception("Restaurant not found")
        r.delete()
        return DeleteRestaurant(success=True)


# ════════════════════════════════════════════════════
# MENU ITEM MUTATIONS
# ════════════════════════════════════════════════════

class CreateMenuItem(graphene.Mutation):

    class Arguments:
        restaurant_id = graphene.String(required=True)
        name          = graphene.String(required=True)
        description   = graphene.String()
        price         = graphene.Float(required=True)
        available     = graphene.Boolean()

    menu_item = graphene.Field(MenuItemType)

    def mutate(root, info, restaurant_id, name, price, description="", available=True):
        restaurant = Restaurant.objects(id=restaurant_id).first()
        if not restaurant:
            raise Exception("Restaurant not found")
        new_item = MenuItem(
            restaurant  = restaurant,
            name        = name,
            description = description,
            price       = price,
            available   = available
        )
        new_item.save()
        return CreateMenuItem(
            menu_item = MenuItemType(
                id            = str(new_item.id),
                name          = new_item.name,
                description   = new_item.description,
                price         = new_item.price,
                available     = new_item.available,
                restaurant_id = str(new_item.restaurant.id)
            )
        )


# ════════════════════════════════════════════════════
# CUSTOMER MUTATIONS
# ════════════════════════════════════════════════════

class CreateCustomer(graphene.Mutation):

    class Arguments:
        name    = graphene.String(required=True)
        email   = graphene.String(required=True)
        address = graphene.String(required=True)
        phone   = graphene.String(required=True)

    customer = graphene.Field(CustomerType)

    def mutate(root, info, name, email, address, phone):
        new_customer = Customer(name=name, email=email, address=address, phone=phone)
        new_customer.save()
        return CreateCustomer(
            customer = CustomerType(
                id      = str(new_customer.id),
                name    = new_customer.name,
                email   = new_customer.email,
                address = new_customer.address,
                phone   = new_customer.phone
            )
        )


# ════════════════════════════════════════════════════
# ORDER INPUT TYPE
# ════════════════════════════════════════════════════

class OrderItemInput(graphene.InputObjectType):
    menu_item_id = graphene.String(required=True)
    quantity     = graphene.Int(required=True)


class CreateOrderInput(graphene.InputObjectType):
    customer_id   = graphene.String(required=True)
    restaurant_id = graphene.String(required=True)
    items         = graphene.List(graphene.NonNull(OrderItemInput), required=True)


# ════════════════════════════════════════════════════
# ORDER MUTATIONS
# ════════════════════════════════════════════════════

def _build_order_type(o):
    """Helper to build OrderType with nested doc references."""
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


class CreateOrder(graphene.Mutation):
    """
    Creates an Order + all its OrderItems and calculates the total.
    Usage:
        mutation {
          createOrder(input: {
            customerId: "...", restaurantId: "...",
            items: [{ menuItemId: "...", quantity: 2 }]
          }) { order { id total status } }
        }
    """

    class Arguments:
        input = CreateOrderInput(required=True)

    order = graphene.Field(OrderType)

    def mutate(root, info, input):
        customer   = Customer.objects(id=input.customer_id).first()
        restaurant = Restaurant.objects(id=input.restaurant_id).first()

        if not customer:
            raise Exception("Customer not found")
        if not restaurant:
            raise Exception("Restaurant not found")

        # Create the order
        new_order = Order(
            customer   = customer,
            restaurant = restaurant,
            status     = "pending",
            total      = 0.0
        )
        new_order.save()

        # Create each OrderItem and accumulate total
        running_total = 0.0
        for item_input in input.items:
            menu_item = MenuItem.objects(id=item_input.menu_item_id).first()
            if not menu_item:
                raise Exception(f"MenuItem {item_input.menu_item_id} not found")
            if not menu_item.available:
                raise Exception(f"MenuItem '{menu_item.name}' is not available")

            line_price = menu_item.price * item_input.quantity
            running_total += line_price

            order_item = OrderItem(
                order     = new_order,
                menu_item = menu_item,
                quantity  = item_input.quantity,
                price     = menu_item.price   # snapshot price
            )
            order_item.save()

        # Save the calculated total back to the order
        new_order.total = running_total
        new_order.save()

        return CreateOrder(order=_build_order_type(new_order))


class UpdateOrderStatus(graphene.Mutation):
    """
    Update an order's status.
    Valid values: pending, preparing, picked_up, on_the_way, delivered
    """

    class Arguments:
        order_id = graphene.String(required=True)
        status   = graphene.String(required=True)

    order = graphene.Field(OrderType)

    def mutate(root, info, order_id, status):
        valid = {"pending", "preparing", "picked_up", "on_the_way", "delivered"}
        if status not in valid:
            raise Exception(f"Invalid status. Choose from: {valid}")
        o = Order.objects(id=order_id).first()
        if not o:
            raise Exception("Order not found")
        o.status = status
        o.save()
        return UpdateOrderStatus(order=_build_order_type(o))


# ════════════════════════════════════════════════════
# DELIVERY PERSON MUTATIONS
# ════════════════════════════════════════════════════

class CreateDeliveryPerson(graphene.Mutation):

    class Arguments:
        name         = graphene.String(required=True)
        phone        = graphene.String(required=True)
        vehicle_type = graphene.String(required=True)

    delivery_person = graphene.Field(DeliveryPersonType)

    def mutate(root, info, name, phone, vehicle_type):
        dp = DeliveryPerson(name=name, phone=phone, vehicle_type=vehicle_type, available=True)
        dp.save()
        return CreateDeliveryPerson(
            delivery_person = DeliveryPersonType(
                id           = str(dp.id),
                name         = dp.name,
                phone        = dp.phone,
                vehicle_type = dp.vehicle_type,
                available    = dp.available
            )
        )


# ════════════════════════════════════════════════════
# DELIVERY MUTATIONS
# ════════════════════════════════════════════════════

class AssignDeliveryInput(graphene.InputObjectType):
    order_id          = graphene.String(required=True)
    delivery_person_id = graphene.String(required=True)


class AssignDelivery(graphene.Mutation):
    """
    Assign a delivery person to an order.
    - Marks the delivery person as unavailable
    - Sets order status to 'preparing'
    - Creates a Delivery record
    """

    class Arguments:
        input = AssignDeliveryInput(required=True)

    delivery = graphene.Field(DeliveryType)

    def mutate(root, info, input):
        order = Order.objects(id=input.order_id).first()
        if not order:
            raise Exception("Order not found")

        dp = DeliveryPerson.objects(id=input.delivery_person_id).first()
        if not dp:
            raise Exception("Delivery person not found")
        if not dp.available:
            raise Exception(f"Delivery person '{dp.name}' is currently unavailable")

        # Check if a delivery already exists for this order
        existing = Delivery.objects(order=order).first()
        if existing:
            raise Exception("Delivery already assigned for this order")

        # Create the delivery
        new_delivery = Delivery(
            order           = order,
            delivery_person = dp,
            status          = "assigned"
        )
        new_delivery.save()

        # Mark delivery person as unavailable
        dp.available = False
        dp.save()

        # Advance order status to 'preparing'
        order.status = "preparing"
        order.save()

        obj = DeliveryType(
            id            = str(new_delivery.id),
            status        = new_delivery.status,
            order_id      = str(new_delivery.order.id),
            pickup_time   = None,
            delivery_time = None
        )
        obj._delivery_person_doc = dp
        return AssignDelivery(delivery=obj)


class UpdateDeliveryStatus(graphene.Mutation):
    """
    Update delivery status: assigned → picked_up → on_the_way → delivered
    When status becomes 'delivered', also updates the order status and
    marks the delivery person as available again.
    """

    class Arguments:
        delivery_id = graphene.String(required=True)
        status      = graphene.String(required=True)

    delivery = graphene.Field(DeliveryType)

    def mutate(root, info, delivery_id, status):
        valid = {"assigned", "picked_up", "on_the_way", "delivered"}
        if status not in valid:
            raise Exception(f"Invalid delivery status. Choose from: {valid}")

        d = Delivery.objects(id=delivery_id).first()
        if not d:
            raise Exception("Delivery not found")

        now = datetime.datetime.utcnow()
        d.status = status

        if status == "picked_up":
            d.pickup_time = now
        elif status == "delivered":
            d.delivery_time = now
            # Free up the delivery person
            dp = d.delivery_person
            dp.available = True
            dp.save()
            # Mark order as delivered
            order = d.order
            order.status = "delivered"
            order.save()

        d.save()

        obj = DeliveryType(
            id            = str(d.id),
            status        = d.status,
            order_id      = str(d.order.id),
            pickup_time   = str(d.pickup_time) if d.pickup_time else None,
            delivery_time = str(d.delivery_time) if d.delivery_time else None
        )
        obj._delivery_person_doc = d.delivery_person
        return UpdateDeliveryStatus(delivery=obj)


# ════════════════════════════════════════════════════
# Root Mutation class — registers all mutations
# ════════════════════════════════════════════════════

class Mutation(graphene.ObjectType):
    # Restaurant
    create_restaurant  = CreateRestaurant.Field()
    update_restaurant  = UpdateRestaurant.Field()
    delete_restaurant  = DeleteRestaurant.Field()

    # Menu Items
    create_menu_item   = CreateMenuItem.Field()

    # Customers
    create_customer    = CreateCustomer.Field()

    # Orders
    create_order       = CreateOrder.Field()
    update_order_status = UpdateOrderStatus.Field()

    # Delivery Persons
    create_delivery_person = CreateDeliveryPerson.Field()

    # Deliveries
    assign_delivery        = AssignDelivery.Field()
    update_delivery_status = UpdateDeliveryStatus.Field()
