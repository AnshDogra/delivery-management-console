
from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Order, Store, User, Rider
from auth import require_admin, require_rider
from schemas import OrderCreate, OrderResponse, StoreResponse
from assignment import assign_rider, lock_assignment

router = APIRouter(tags=["Order Management"])


# GET ALL STORES
@router.get("/stores", response_model=list[StoreResponse])
def get_stores(
    db: Session = Depends(get_db),
    user: User = Depends(require_admin)
):
    return db.query(Store).order_by(Store.id).all()


# CREATE ORDER
@router.post(
    "/orders",
    response_model=OrderResponse,
    status_code=201
)
def create_order(
    data: OrderCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin)
):

    store = db.get(Store, data.store_id)

    if not store:
        raise HTTPException(
            status_code=404,
            detail="Store not found"
        )

    order = Order(
        store_id=data.store_id,
        customer_latitude=data.customer_latitude,
        customer_longitude=data.customer_longitude,
        amount=data.amount,
        status="placed"
    )

    db.add(order)
    db.commit()
    db.refresh(order)

    return order


# GET ALL ORDERS
@router.get("/orders", response_model=list[OrderResponse])
def get_orders(
    db: Session = Depends(get_db),
    user: User = Depends(require_admin)
):
    return db.query(Order).order_by(
        Order.id.desc()
    ).all()


# GET SINGLE ORDER
@router.get(
    "/orders/{order_id}",
    response_model=OrderResponse
)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin)
):

    order = db.get(Order, order_id)

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order



# ACCEPT ORDER
@router.patch(
    "/orders/{order_id}/accept",
    response_model=OrderResponse
)
def accept_order(
    order_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin)
):

    lock_assignment(db)

    order = db.query(Order).filter(
        Order.id == order_id
    ).with_for_update().first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status != "placed":
        raise HTTPException(
            status_code=409,
            detail="Only placed orders can be accepted"
        )

    now = datetime.now(timezone.utc)

    if now - order.created_at >= timedelta(minutes=2):

        order.status = "cancelled"
        order.cancelled_at = now

        db.commit()

        raise HTTPException(
            status_code=409,
            detail="Order expired and was cancelled"
        )

    order.status = "accepted"
    order.accepted_at = now

    # Automatically assign nearest rider
    assign_rider(db, order)

    db.commit()
    db.refresh(order)

    return order

@router.patch(
    "/orders/{order_id}/cancel",
    response_model=OrderResponse
)
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin)
):

    order = db.query(Order).filter(
        Order.id == order_id
    ).with_for_update().first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status not in ["placed", "accepted"]:
        raise HTTPException(
            status_code=409,
            detail="This order cannot be cancelled"
        )

    order.status = "cancelled"
    order.cancelled_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(order)

    return order


# RIDER'S OWN ORDERS
@router.get(
    "/rider/orders",
    response_model=list[OrderResponse]
)
def rider_orders(
    db: Session = Depends(get_db),
    user: User = Depends(require_rider)
):

    rider = db.query(Rider).filter(
        Rider.user_id == user.id
    ).first()

    if not rider:
        raise HTTPException(
            status_code=404,
            detail="Rider profile not found"
        )

    return db.query(Order).filter(
        Order.rider_id == rider.id
    ).order_by(Order.id.desc()).all()
    
# GET ALL RIDERS
@router.get("/riders")
def get_riders(
    db: Session = Depends(get_db),
    user: User = Depends(require_admin)
):

    riders = db.query(Rider).order_by(Rider.id).all()

    result = []

    for rider in riders:

        rider_user = db.get(User, rider.user_id)

        active_orders = db.query(Order).filter(
            Order.rider_id == rider.id,
            Order.status.in_([
                "rider_assigned",
                "picked_up"
            ])
        ).all()

        result.append({
            "id": rider.id,
            "name": rider_user.name,
            "latitude": rider.latitude,
            "longitude": rider.longitude,
            "active_orders": len(active_orders),
            "order_ids": [
                order.id for order in active_orders
            ],
            "available": len(active_orders) < 2
        })

    return result
