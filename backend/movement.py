
from datetime import datetime, timezone

from models import Rider, Order, Store
from assignment import haversine


# Simulated movement: 40 metres per tick
SPEED_KM = 0.04


def move_towards(rider, target_lat, target_lon):

    distance = haversine(
        rider.latitude,
        rider.longitude,
        target_lat,
        target_lon
    )

    # Rider reaches destination
    if distance <= SPEED_KM:

        rider.latitude = target_lat
        rider.longitude = target_lon

        return True

    # Move a small distance towards destination
    ratio = SPEED_KM / distance

    rider.latitude += (
        target_lat - rider.latitude
    ) * ratio

    lon_difference = (
        target_lon - rider.longitude + 180
    ) % 360 - 180

    rider.longitude = (
        rider.longitude + lon_difference * ratio + 180
    ) % 360 - 180

    return False


def move_riders(db):

    riders = db.query(Rider).all()

    for rider in riders:

        # Get active orders
        active_orders = db.query(Order).filter(
            Order.rider_id == rider.id,
            Order.status.in_([
                "rider_assigned",
                "picked_up"
            ])
        ).order_by(
            Order.assigned_at,
            Order.id
        ).all()

        if not active_orders:
            continue

        # Finish picked-up order first
        order = next(
            (
                o for o in active_orders
                if o.status == "picked_up"
            ),
            active_orders[0]
        )

        # PHASE 1: Move towards store
        if order.status == "rider_assigned":

            store = db.get(Store, order.store_id)

            if not store:
                continue

            reached = move_towards(
                rider,
                store.latitude,
                store.longitude
            )

            if reached:

                order.status = "picked_up"

                order.picked_up_at = datetime.now(
                    timezone.utc
                )

                print(f"Order {order.id} picked up")

        # PHASE 2: Move towards customer
        elif order.status == "picked_up":

            reached = move_towards(
                rider,
                order.customer_latitude,
                order.customer_longitude
            )

            if reached:

                order.status = "delivered"

                order.delivered_at = datetime.now(
                    timezone.utc
                )

                print(f"Order {order.id} delivered")

    db.flush()
