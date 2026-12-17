
import random
from datetime import datetime, timezone, timedelta
from decimal import Decimal

from database import SessionLocal, Base, engine
from models import User, Store, Rider, Order
from auth import hash_password
from assignment import lock_assignment
from seed_users import seed_users
from seed_stores import seed_stores

random.seed(42)


def seed_data():

    Base.metadata.create_all(bind=engine)

    seed_users()
    seed_stores()

    db = SessionLocal()

    try:

        lock_assignment(db)

        # CREATE 10 RIDERS
        for i in range(2, 11):

            email = f"rider{i}@delivery.com"

            user = db.query(User).filter_by(
                email=email
            ).first()

            if not user:

                user = User(
                    name=f"Rider {i}",
                    email=email,
                    password_hash=hash_password("Rider@123"),
                    role="rider"
                )

                db.add(user)
                db.flush()

            rider = db.query(Rider).filter_by(
                user_id=user.id
            ).first()

            if not rider:

                db.add(
                    Rider(
                        user_id=user.id,
                        latitude=21.1458 + random.uniform(
                            -0.012, 0.012
                        ),
                        longitude=79.0882 + random.uniform(
                            -0.012, 0.012
                        )
                    )
                )

        db.flush()

        stores = db.query(Store).all()
        riders = db.query(Rider).order_by(Rider.id).all()

        active_counts = {}

        for rider in riders:

            active_counts[rider.id] = db.query(Order).filter(
                Order.rider_id == rider.id,
                Order.status.in_(["rider_assigned", "picked_up"])
            ).count()

        existing_count = db.query(Order).count()
        now = datetime.now(timezone.utc)

        # CREATE 200 ORDERS
        for i in range(existing_count, 200):

            store = random.choice(stores)

            if i < 160:
                status = "delivered"
            elif i < 190:
                status = "cancelled"
            elif i < 194:
                status = "rider_assigned"
            elif i < 196:
                status = "picked_up"
            elif i < 198:
                status = "accepted"
            else:
                status = "placed"

            rider = None

            if status == "delivered":
                rider = random.choice(riders)

            elif status in ["rider_assigned", "picked_up"]:

                available = [
                    r for r in riders
                    if active_counts[r.id] < 2
                ]

                if available:
                    rider = random.choice(available)
                    active_counts[rider.id] += 1
                else:
                    status = "accepted"

            if status in ["delivered", "cancelled"]:

                created = now - timedelta(
                    minutes=random.randint(30, 1440)
                )

            else:
                created = now - timedelta(seconds=40)

            order = Order(
                store_id=store.id,
                rider_id=rider.id if rider else None,

                customer_latitude=21.1458 + random.uniform(
                    -0.015, 0.015
                ),

                customer_longitude=79.0882 + random.uniform(
                    -0.015, 0.015
                ),

                amount=Decimal(random.randint(100, 1500)),
                status=status,
                created_at=created
            )

            if status in [
                "accepted",
                "rider_assigned",
                "picked_up",
                "delivered"
            ]:
                order.accepted_at = created + timedelta(seconds=10)

            if status in [
                "rider_assigned",
                "picked_up",
                "delivered"
            ]:
                order.assigned_at = created + timedelta(seconds=11)

            if status in ["picked_up", "delivered"]:
                order.picked_up_at = created + timedelta(seconds=25)

            if status == "delivered":
                order.delivered_at = created + timedelta(minutes=10)

            if status == "cancelled":
                order.cancelled_at = created + timedelta(minutes=2)

            db.add(order)

        db.commit()

        print("\nSeed data created successfully!")
        print("------------------------------")
        print("Users:", db.query(User).count())
        print("Stores:", db.query(Store).count())
        print("Riders:", db.query(Rider).count())
        print("Orders:", db.query(Order).count())

        print("\nOrders by status:")

        for status in [
            "placed",
            "accepted",
            "rider_assigned",
            "picked_up",
            "delivered",
            "cancelled"
        ]:

            count = db.query(Order).filter_by(
                status=status
            ).count()

            print(f"{status}: {count}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
