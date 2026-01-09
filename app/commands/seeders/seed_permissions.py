from app.models.database import db_connection, Permission
from app.core.constants import DEFAULT_PERMISSIONS
import logging

def seed_permissions():
    """
    Seed default permissions into the database.
    """
    with db_connection() as db:
        try:
            # Check if permissions already exist
            existing_permissions = db.query(Permission).count()
            if existing_permissions > 0:
                logging.info("Permissions already seeded. Skipping seeding.")
                return

            for perm_name in DEFAULT_PERMISSIONS:
                existing_permission = db.query(Permission).filter(Permission.name == perm_name).first()
                if not existing_permission:
                    new_permission = Permission(name=perm_name)
                    db.add(new_permission)
            db.commit()

            logging.info("Default permissions seeded successfully.")
        except Exception as e:
            db.rollback()
            logging.error(f"Error seeding permissions: {e}")
            raise e
        finally:
            logging.info("Seeding permissions process completed.")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    seed_permissions()