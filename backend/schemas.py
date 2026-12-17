from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict


class OrderCreate(BaseModel):
    store_id: int = Field(gt=0)

    customer_latitude: float = Field(
        ge=-90, le=90, allow_inf_nan=False
    )

    customer_longitude: float = Field(
        ge=-180, le=180, allow_inf_nan=False
    )

    amount: Decimal = Field(
        gt=0, max_digits=12, decimal_places=2
    )


class OrderResponse(BaseModel):
    id: int
    store_id: int
    rider_id: int | None

    customer_latitude: float
    customer_longitude: float

    amount: Decimal
    status: str

    created_at: datetime
    accepted_at: datetime | None
    assigned_at: datetime | None
    picked_up_at: datetime | None
    delivered_at: datetime | None
    cancelled_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class StoreResponse(BaseModel):
    id: int
    name: str
    latitude: float
    longitude: float

    model_config = ConfigDict(from_attributes=True)