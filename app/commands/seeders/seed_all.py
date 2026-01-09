from app.commands.seeders import seed_permissions,seed_admin,seed_roles,seed_assign_permissions
import logging


def seed_all():
    """
    Run all seeders in sequence.
    """
    logging.basicConfig(level=logging.INFO)
    logging.info("Starting database seeding process...")
    
    seed_permissions.seed_permissions()
    seed_roles.seed_roles()
    seed_assign_permissions.assign_permissions_to_admin()
    seed_admin.seed_admin()
    
    logging.info("Database seeding process completed.")


if __name__ == "__main__":
    seed_all()

    # python -m app.commands.seeders.seed_all 