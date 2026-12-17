
from database import SessionLocal
from models import User, Rider
from auth import hash_password


def seed_users():

    db = SessionLocal()

    try:

        admin = db.query(User).filter_by(
            email="admin@delivery.com"
        ).first()

        if not admin:
            admin = User(
                name="Admin",
                email="admin@delivery.com",
                password_hash=hash_password("Admin@123"),
                role="admin"
            )

            db.add(admin)

        rider = db.query(User).filter_by(
            email="rider@delivery.com"
        ).first()

        if not rider:
            rider = User(
                name="Rider 1",
                email="rider@delivery.com",
                password_hash=hash_password("Rider@123"),
                role="rider"
            )

            db.add(rider)

        db.flush()

        rider_profile = db.query(Rider).filter_by(
            user_id=rider.id
        ).first()

        if not rider_profile:
            db.add(
                Rider(
                    user_id=rider.id,
                    latitude=21.1458,
                    longitude=79.0882
                )
            )

        db.commit()

        print("Demo users created successfully!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_users()
