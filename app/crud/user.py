from sqlalchemy.orm import Session
from app.models.database import User
from app.core.security import hash_password
from uuid import UUID
from app.schemas.user import UserCreate, UserUpdate
from app.crud.base import CRUDBase
from fastapi import HTTPException, status

MODEL = User

class CRUDUser(CRUDBase[MODEL, None]):
    def create_user(self, db:Session, record_create:UserCreate):
        # check if user exists
        existing_record = self.get_by_field(db, "email", records_create.email)
        if existing_record:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="User with this email already exists"
            )
        
        record_data = record_create.model_dump()
        record_data["password"] = hash_password(record_data["password"])    

        new_user = self.create(db, UserCreate(**record_data))

        db.commit()
        db.refresh(new_user)

        return new_user
    
    def update_user(self,db:Session, uid:UUID, record_update:UserUpdate):
        # check if user exists
        existing_record = self.get_by_field(db, "uid", uid)
        if not existing_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # if email is being updated, check for duplicates
        if record_update.email:
            existing_record = self.get_by_field(db, "email", record_update.email)
            if existing_record and existing_record.uid != uid:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="User with this email already exists"
                )

        # if password is being updated, hash it
        if hasattr(record_update, "password") and record_update.password:
            record_update.password = hash_password(record_update.password)   
        
        update_user = self.update(db,existing_record, record_update)

        db.commit()
        db.refresh(update_user)

        return update_user



crud_user = CRUDUser(MODEL)