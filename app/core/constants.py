# Role ID's 
ROLE_ADMIN_ID = 1
ROLE_USER_ID = 2

DEFAULT_ROLES = [
    {"id": ROLE_ADMIN_ID, "name": "admin"},
    {"id": ROLE_USER_ID, "name": "user",},
]

DEFAULT_PERMISSIONS = [
    "settings_manage",
    "view_users",
    "manage_users",
    "view_roles",
    "manage_roles",
    "view_permissions",
    "manage_permissions",
    "view_role_permissions",
    "manage_role_permissions",
    "email-configure",
]