from database import SessionLocal
from models import Store


stores = [
    ("Fresh Mart", 21.1458, 79.0882),
    ("City Grocery", 21.1495, 79.0840),
    ("Food Express", 21.1402, 79.0920),
    ("Daily Essentials", 21.1520, 79.0900),
    ("Quick Basket", 21.1430, 79.0800)
]


def seed_stores():

    db = SessionLocal()

    try:

        for name, latitude, longitude in stores:

            existing = db.query(Store).filter_by(
                name=name
            ).first()

            if not existing:

                store = Store(
                    name=name,
                    latitude=latitude,
                    longitude=longitude
                )

                db.add(store)

        db.commit()

        print("5 demo stores created or already present!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_stores()