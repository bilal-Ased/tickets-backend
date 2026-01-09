from sqlalchemy.orm import Session
from app.models.database import Permission
from app.crud.base import CRUDBase
from app.schemas.permissions import PermissionCreate, PermissionUpdate
from uuid import UUID
from fastapi import HTTPException, status

MODEL = Permission

class CRUDPermission(CRUDBase[MODEL, None]):
    def create_permission(self, db:Session, record_create:PermissionCreate):
        # check if permission exists
        existing_record = self.get_by_field(db, "name", record_create.name)
        if existing_record:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Permission with this name already exists"
            )
        
        new_permission = self.create(db, record_create)

        db.commit()
        db.refresh(new_permission)

        return new_permission
    
    def update_permission(self,db:Session, uid:UUID, record_update:PermissionUpdate):
        # check if permission exists
        existing_record = self.get_by_field(db, "uid", uid)
        if not existing_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Permission not found"
            )
        
        # if name is being updated, check for duplicates
        if record_update.name:
            existing_record = self.get_by_field(db, "name", record_update.name)
            if existing_record and existing_record.uid != uid:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Permission with this name already exists"
                )

        update_permission = self.update(db,existing_record, record_update)

        db.commit()
        db.refresh(update_permission)

        return update_permission


crud_permission = CRUDPermission(MODEL)