
import asyncio
import logging
from movement import move_riders
from datetime import datetime, timezone, timedelta

from database import SessionLocal
from models import Order
from assignment import assign_rider, lock_assignment


logger = logging.getLogger(__name__)


# Cancel orders older than 2 minutes
def cancel_expired_orders(db):

    now = datetime.now(timezone.utc)
    expiry_time = now - timedelta(minutes=2)

    expired_orders = db.query(Order).filter(
        Order.status == "placed",
        Order.created_at <= expiry_time
    ).with_for_update().all()

    for order in expired_orders:

        order.status = "cancelled"
        order.cancelled_at = now

        print(f"Order {order.id} automatically cancelled")

    db.flush()


# Retry assignment for waiting orders
def assign_waiting_orders(db):

    waiting_orders = db.query(Order).filter(
        Order.status == "accepted"
    ).order_by(
        Order.accepted_at,
        Order.id
    ).with_for_update().all()

    for order in waiting_orders:

        rider = assign_rider(db, order)

        if rider:
            print(
                f"Order {order.id} assigned to Rider {rider.id}"
            )


# Execute background operations

def run_background_jobs():

    db = SessionLocal()

    try:

        lock_assignment(db)

        cancel_expired_orders(db)

        move_riders(db)

        assign_waiting_orders(db)

        db.commit()

    except Exception:

        db.rollback()
        logger.exception("Background job failed")

    finally:

        db.close()

# Run background jobs every second
async def background_worker(stop_event):

    print("Background worker started")

    while not stop_event.is_set():

        await asyncio.to_thread(run_background_jobs)

        try:
            await asyncio.wait_for(
                stop_event.wait(),
                timeout=1
            )

        except asyncio.TimeoutError:
            pass

    print("Background worker stopped")
