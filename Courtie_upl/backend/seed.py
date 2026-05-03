from .database import Base, SessionLocal, engine
from .models import Venue


SEED_VENUES = [
    {
        "name": "Central Stadium",
        "sport_type": "football",
        "description": "Large outdoor stadium suitable for football and running.",
        "address": "29/3 Satpayev Street, Almaty",
        "latitude": 43.2383,
        "longitude": 76.9246,
        "condition": "good",
    },
    {
        "name": "Medeu High Mountain Sports Complex",
        "sport_type": "ice_skating",
        "description": "Outdoor mountain skating venue with a large public rink.",
        "address": "465 Gornaya Street, Almaty",
        "latitude": 43.1570,
        "longitude": 77.0586,
        "condition": "excellent",
    },
    {
        "name": "Almaty Arena",
        "sport_type": "ice_hockey",
        "description": "Indoor arena used for ice sports and public skating sessions.",
        "address": "Nauryzbay District, Almaty",
        "latitude": 43.2648,
        "longitude": 76.8216,
        "condition": "excellent",
    },
    {
        "name": "Halyk Arena",
        "sport_type": "ice_hockey",
        "description": "Indoor ice arena with modern facilities for hockey and skating.",
        "address": "Almaty, near Kuldja Road",
        "latitude": 43.3004,
        "longitude": 76.9991,
        "condition": "excellent",
    },
    {
        "name": "Shymbulak Mountain Resort",
        "sport_type": "skiing",
        "description": "Mountain sports area for skiing and snowboarding.",
        "address": "25 Gornaya Street, Almaty",
        "latitude": 43.1283,
        "longitude": 77.0801,
        "condition": "good",
    },
    {
        "name": "First President's Park Courts",
        "sport_type": "basketball",
        "description": "Public outdoor court area inside a popular city park.",
        "address": "Al-Farabi Avenue, Almaty",
        "latitude": 43.1938,
        "longitude": 76.8866,
        "condition": "good",
    },
    {
        "name": "Atakent Tennis Courts",
        "sport_type": "tennis",
        "description": "Outdoor tennis courts near the Atakent exhibition area.",
        "address": "42 Timiryazev Street, Almaty",
        "latitude": 43.2255,
        "longitude": 76.9094,
        "condition": "average",
    },
    {
        "name": "Terrenkur Outdoor Courts",
        "sport_type": "basketball",
        "description": "Neighborhood outdoor courts near the walking route.",
        "address": "Dostyk Avenue area, Almaty",
        "latitude": 43.2218,
        "longitude": 76.9607,
        "condition": "average",
    },
]


def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        for venue_data in SEED_VENUES:
            venue = (
                db.query(Venue)
                .filter(Venue.name == venue_data["name"])
                .first()
            )
            if venue is None:
                db.add(Venue(**venue_data))
            else:
                for field, value in venue_data.items():
                    setattr(venue, field, value)

        db.commit()
        print(f"Seeded {len(SEED_VENUES)} venues.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
