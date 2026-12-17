
from math import radians, sin, cos, sqrt, atan2
from datetime import datetime, timezone

from sqlalchemy import text
from models import Rider, Order, Store


ACTIVE_STATUSES = ["rider_assigned", "picked_up"]


# Prevent simultaneous assignments
def lock_assignment(db):
    db.execute(
        text("SELECT pg_advisory_xact_lock(20261217)")
    )


# Calculate distance in kilometres
def haversine(lat1, lon1, lat2, lon2):

    radius = 6371

    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1))
        * cos(radians(lat2))
        * sin(dlon / 2) ** 2
    )

    a = min(1.0, max(0.0, a))

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return radius * c


# Find nearest available rider
def find_nearest_rider(db, store):

    riders = db.query(Rider).order_by(Rider.id).all()

    nearest_rider = None
    minimum_distance = float("inf")

    for rider in riders:

        active_orders = db.query(Order).filter(
            Order.rider_id == rider.id,
            Order.status.in_(ACTIVE_STATUSES)
        ).count()

        # Maximum 2 active orders
        if active_orders >= 2:
            continue

        distance = haversine(
            rider.latitude,
            rider.longitude,
            store.latitude,
            store.longitude
        )

        if distance < minimum_distance:
            minimum_distance = distance
            nearest_rider = rider

    return nearest_rider


# Automatically assign rider
def assign_rider(db, order):

    if order.status != "accepted":
        return None

    store = db.get(Store, order.store_id)

    if not store:
        return None

    rider = find_nearest_rider(db, store)

    if rider is None:
        return None

    order.rider_id = rider.id
    order.status = "rider_assigned"
    order.assigned_at = datetime.now(timezone.utc)

    db.flush()

    return rider
