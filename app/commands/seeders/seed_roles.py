from app.models.database import db_connection, Role
from app.core.constants import DEFAULT_ROLES
from sqlalchemy import  text
import logging


def seed_roles():
    with db_connection() as db:
        try:
             # Check if roles already exist
            existing_roles = db.query(Role).count()
            if existing_roles > 0:
                logging.info("Roles already seeded. Skipping seeding.")
                return
            for role_data in DEFAULT_ROLES:
                existing_role = db.query(Role).filter(Role.id == role_data["id"]).first()
                if not existing_role:
                    new_role = Role(**role_data)
                    db.add(new_role)
            db.commit()

            db.execute(text("""
                    SELECT setval(
                        pg_get_serial_sequence('roles', 'id'),
                        COALESCE((SELECT MAX(id) FROM roles), 1)
                    );
                """))
            db.commit() 

            logging.info("Default roles seeded successfully.")
        except Exception as e:
            db.rollback()
            logging.error(f"Error seeding roles: {e}")
            raise e
        finally:
            logging.info("Seeding roles process completed.")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    seed_roles() 

