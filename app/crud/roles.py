from sqlalchemy.orm import Session
from app.models.database import Role
from app.crud.base import CRUDBase
from app.schemas.roles import RoleCreate, RoleUpdate
from uuid import UUID
from fastapi import HTTPException, status

MODEL = Role

class CRUDRole(CRUDBase[MODEL, None]):
    def create_role(self, db:Session, record_create:RoleCreate):
        # check if role exists
        existing_record = self.get_by_field(db, "name", record_create.name)
        if existing_record:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Role with this name already exists"
            )
        
        new_role = self.create(db, record_create)

        db.commit()
        db.refresh(new_role)

        return new_role
    
    def update_role(self,db:Session, uid:UUID, record_update:RoleUpdate):
        # check if role exists
        existing_record = self.get_by_field(db, "uid", uid)
        if not existing_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )
        
        # if name is being updated, check for duplicates
        if record_update.name:
            existing_record = self.get_by_field(db, "name", record_update.name)
            if existing_record and existing_record.uid != uid:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Role with this name already exists"
                )

        update_role = self.update(db,existing_record, record_update)

        db.commit()
        db.refresh(update_role)

        return update_role

crud_role = CRUDRole(MODEL)