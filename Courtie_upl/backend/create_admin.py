try:
    from .database import Base, SessionLocal, engine
    from .main import get_password_hash
    from .models import User
except ImportError:
    from pathlib import Path
    import sys

    sys.path.append(str(Path(__file__).resolve().parents[1]))
    from backend.database import Base, SessionLocal, engine
    from backend.main import get_password_hash
    from backend.models import User


ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "CourtieAdmin_2026!"


def create_admin_user():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        existing_admin = (
            db.query(User)
            .filter(User.username == ADMIN_USERNAME)
            .first()
        )
        if existing_admin is not None:
            print("Admin user already exists. No duplicate created.")
            return

        admin = User(
            username=ADMIN_USERNAME,
            hashed_password=get_password_hash(ADMIN_PASSWORD),
            display_name="Courtie Admin",
            age_group="18_plus",
            default_skill="intermediate",
            favorite_sport="football",
            role="admin",
        )
        db.add(admin)
        db.commit()
        print("Admin user created successfully.")
        print(f"Username: {ADMIN_USERNAME}")
        print(f"Password: {ADMIN_PASSWORD}")
    finally:
        db.close()


if __name__ == "__main__":
    create_admin_user()
