from sqlalchemy.orm import Session
from app.models.database import RolePermission
from app.crud.base import CRUDBase
from app.schemas.role_permission import RolePermissionCreate, RolePermissionUpdate , RolePermissionAssign
from fastapi import HTTPException, status
from uuid import UUID
from app.crud.roles import crud_role
from app.crud.permissions import crud_permission

MODEL = RolePermission

class CRUDRolePermission(CRUDBase[MODEL, None]):
    def create_role_permission(self,db:Session, record_create:RolePermissionCreate):
        # chekc if role and permission exists
        role =crud_role.get_by_field(db, "id", record_create.role_id)
        permission =crud_permission.get_by_field(db, "id", record_create.permission_id)
        if not role or not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role or Permission not found"
            )
        
        # prevent duplicates
        existing_record = db.query(MODEL).filter(
            MODEL.role_id == record_create.role_id,
            MODEL.permission_id == record_create.permission_id
        ).first()

        if existing_record:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="This permission is already assigned to the role"
            )

        record = record_create.model_dump()
        new_record = RolePermissionCreate(**record)

        return self.create(db, new_record) 
    

    def update_role_permission(self,db:Session, uid:UUID, record_update:RolePermissionUpdate):
        # check to see if record exits
        exitsing_record = self.get_by_field(db, "uid", uid)
        if not exitsing_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role-Permission record not found"
            )
        
        record = self.update(db, exitsing_record, record_update)
        return record
    
    def assign_records(self,db:Session, record_assign:RolePermissionAssign):
        result = [] 
        for perm_id in record_assign.permission_id:
            record_data = RolePermissionCreate(role_id=record_assign.role_id, permission_id=perm_id)
            try:
                record = self.create_role_permission(db, record_data)
                result.append(record)
            except HTTPException as e:
                 if e.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY:
                    continue
                 else:
                    raise e
                 
        return result
    
    def deAssign_records(self, db:Session,record_assign:RolePermissionAssign):
        removed = []
        not_found = []
        for perm_id in record_assign.permission_id:
            existing_record = db.query(MODEL).filter(
                MODEL.role_id == record_assign.role_id,
                MODEL.permission_id == perm_id
            ).first()
            if existing_record:
                db.delete(existing_record)
                removed.append(perm_id)
            else:
                not_found.append(perm_id)
        
        db.commit()
        
        detail = f"Removed {len(removed)} permissions from role."
        if not_found:
            detail += f" {len(not_found)} permissions were not found."

        return {
            "removed": removed,
            "not_found": not_found,
            "detail": detail
        }



crud_role_permission = CRUDRolePermission(MODEL)