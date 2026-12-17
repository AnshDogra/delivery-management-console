
from sqlalchemy import (
    Column, Integer, String, Float, Numeric,
    ForeignKey, DateTime, CheckConstraint
)
from sqlalchemy.sql import func
from database import Base, engine


# USER TABLE
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)

    __table_args__ = (
        CheckConstraint("role IN ('admin', 'rider')"),
    )


# STORE TABLE
class Store(Base):
    __tablename__ = "stores"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    __table_args__ = (
        CheckConstraint("latitude BETWEEN -90 AND 90"),
        CheckConstraint("longitude BETWEEN -180 AND 180"),
    )


# RIDER TABLE
class Rider(Base):
    __tablename__ = "riders"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    __table_args__ = (
        CheckConstraint("latitude BETWEEN -90 AND 90"),
        CheckConstraint("longitude BETWEEN -180 AND 180"),
    )


# ORDER TABLE
class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    store_id = Column(
        Integer,
        ForeignKey("stores.id"),
        nullable=False
    )

    rider_id = Column(
        Integer,
        ForeignKey("riders.id"),
        nullable=True,
        index=True
    )

    customer_latitude = Column(Float, nullable=False)
    customer_longitude = Column(Float, nullable=False)

    amount = Column(Numeric(12, 2), nullable=False)

    status = Column(
        String(30),
        default="placed",
        nullable=False,
        index=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    accepted_at = Column(DateTime(timezone=True))
    assigned_at = Column(DateTime(timezone=True))
    picked_up_at = Column(DateTime(timezone=True))
    delivered_at = Column(DateTime(timezone=True))
    cancelled_at = Column(DateTime(timezone=True))

    __table_args__ = (
        CheckConstraint("amount > 0"),
        CheckConstraint(
            "customer_latitude BETWEEN -90 AND 90"
        ),
        CheckConstraint(
            "customer_longitude BETWEEN -180 AND 180"
        ),
        CheckConstraint(
            "status IN ('placed', 'accepted', "
            "'rider_assigned', 'picked_up', "
            "'delivered', 'cancelled')"
        ),
        CheckConstraint(
            "status NOT IN "
            "('rider_assigned', 'picked_up', 'delivered') "
            "OR rider_id IS NOT NULL"
        ),
    )


# CREATE ALL TABLES
if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("All database tables created successfully!")
