from fastapi import HTTPException, status
from typing import Type, TypeVar, Generic, List, Any, Optional, Dict
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, func
from pydantic import BaseModel
import logging

ModelType = TypeVar("ModelType")
SchemaType = TypeVar("SchemaType", bound=BaseModel)

logger = logging.getLogger(__name__)


class CRUDBase(Generic[ModelType, SchemaType]):
    def __init__(self, model: Type[ModelType]):
        self.model = model

    # =========================
    # GET SINGLE RECORD
    # =========================
    def get_by_field(
        self,
        db: Session,
        field: str,
        value: Any
    ) -> Optional[ModelType]:
        if not hasattr(self.model, field):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid field: {field}",
            )

        column = getattr(self.model, field)

        if isinstance(value, str):
            return (
                db.query(self.model)
                .filter(func.lower(column) == value.lower())
                .first()
            )

        return db.query(self.model).filter(column == value).first()

    def get_by_fields(
        self,
        db: Session,
        filters: Dict[str, Any]
    ) -> Optional[ModelType]:
        invalid_fields = [
            field for field in filters if not hasattr(self.model, field)
        ]

        if invalid_fields:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid field(s): {', '.join(invalid_fields)}",
            )

        conditions = [
            getattr(self.model, field) == value
            for field, value in filters.items()
        ]

        return db.query(self.model).filter(and_(*conditions)).first()

    # =========================
    # READ MULTIPLE RECORDS
    # =========================
    def read_records(
        self,
        db: Session,
        *,
        filters: Optional[Dict[str, Any]] = None,
        relationships: Optional[List[str]] = None,
        order_by: Optional[Any] = None,
    ) -> List[ModelType]:
        query = db.query(self.model)

        # Relationships
        if relationships:
            for relation in relationships:
                if not hasattr(self.model, relation):
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Invalid relationship: {relation}",
                    )
                query = query.options(joinedload(getattr(self.model, relation)))

        # Filters
        if filters:
            invalid_fields = [
                field for field in filters if not hasattr(self.model, field)
            ]
            if invalid_fields:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid filter field(s): {', '.join(invalid_fields)}",
                )

            conditions = [
                getattr(self.model, field) == value
                for field, value in filters.items()
            ]
            query = query.filter(and_(*conditions))

        # Ordering
        if order_by is not None:
            query = query.order_by(order_by)

        return query.all()

    # =========================
    # CREATE
    # =========================
    def create(
        self,
        db: Session,
        *,
        obj_in: SchemaType
    ) -> ModelType:
        db_obj = self.model(**obj_in.model_dump())
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    # =========================
    # UPDATE
    # =========================
    def update(
        self,
        db: Session,
        *,
        db_obj: ModelType,
        obj_in: SchemaType | Dict[str, Any]
    ) -> ModelType:
        if isinstance(obj_in, BaseModel):
            update_data = obj_in.model_dump(exclude_unset=True)
        elif isinstance(obj_in, dict):
            update_data = obj_in
        else:
            raise ValueError("obj_in must be a Pydantic model or dict")

        for field, value in update_data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)

        db.commit()
        db.refresh(db_obj)
        return db_obj

    # =========================
    # DELETE (OPTIONAL)
    # =========================
    def delete(self, db: Session, *, db_obj: ModelType) -> ModelType:
        db.delete(db_obj)
        db.commit()
        return db_obj
