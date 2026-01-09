from app.models.database import db_connection, Role,Permission ,RolePermission
from app.core.constants import ROLE_ADMIN_ID
import logging

def assign_permissions_to_admin():
    with db_connection() as db:
        try:
            # Fetch the admin role
            admin_role = db.query(Role).filter(Role.id == ROLE_ADMIN_ID).first()
            if not admin_role:
                logging.error("Admin role not found. Cannot assign permissions.")
                return

            # Fetch all permissions
            all_permissions = db.query(Permission).all()
            if not all_permissions:
                logging.error("No permissions found to assign.")
                return

            # Assign each permission to the admin role if not already assigned
            for permission in all_permissions:
                existing_assignment = db.query(RolePermission).filter(
                    RolePermission.role_id == admin_role.id,
                    RolePermission.permission_id == permission.id
                ).first()
                if not existing_assignment:
                    new_assignment = RolePermission(
                        role_id=admin_role.id,
                        permission_id=permission.id
                    )
                    db.add(new_assignment)

            db.commit()
            logging.info("All permissions assigned to admin role successfully.")
        except Exception as e:
            db.rollback()
            logging.error(f"Error assigning permissions to admin role: {e}")
            raise e
        finally:
            logging.info("Assigning permissions to admin role process completed.")

# if __name__ == "__main__":
#     logging.basicConfig(level=logging.INFO)
#     assign_permissions_to_admin()


