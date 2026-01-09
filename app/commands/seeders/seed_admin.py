from app.models.database import db_connection, User
from app.core.constants import ROLE_ADMIN_ID
from app.core.security import hash_password
import os
import logging

def seed_admin():
    """
    Seed a default admin user into the database.
    """
    with db_connection() as db:
        try:
            # Check if admin user already exists
            existing_admin = db.query(User).filter(User.role_id == ROLE_ADMIN_ID).first()
            if existing_admin:
                logging.info("Admin user already exists. Skipping seeding.")
                return

            admin_email = os.getenv("ADMIN_EMAIL")
            admin_password = os.getenv("ADMIN_PASSWORD")

            if not admin_email or not admin_password:
                raise ValueError("ADMIN_EMAIL and ADMIN_PASSWORD must be set in environment variables.")

            hashed_password = hash_password(admin_password)
            new_admin = User(
                email=admin_email,
                password=hashed_password,
                role_id=ROLE_ADMIN_ID
            )
            db.add(new_admin)
            db.commit()
            logging.info("Admin user seeded successfully.")
        except Exception as e:
            logging.error(f"Error seeding admin user: {e}")
            db.rollback()
        finally:
            logging.info("Seeding admin user process completed.")


if __name__ == "__main__" :
    logging.basicConfig(level=logging.INFO)
    seed_admin()

                