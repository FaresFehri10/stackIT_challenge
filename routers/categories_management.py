from typing import Annotated, Optional

from alembic.util import status
from fastapi import APIRouter, Depends, HTTPException ,status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Category


router = APIRouter(
    prefix='/categories',
    tags=['Admin : Categories Management']
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]



#Add new category
class CategoryRequest(BaseModel):
    category_type: str
    description: Optional[str] = None

""" 

 Categories Managment 

"""

@router.post("/add-category" , status_code=status.HTTP_201_CREATED)
def add_category(
    category_request: CategoryRequest,
    db: db_dependency
):
    new_category = Category(
        category_type=category_request.category_type,
        description=category_request.description
    )

    db.add(new_category)
    db.commit()
    db.refresh(new_category)

    return new_category

@router.delete("/del-category/{cat_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    db: db_dependency,
    cat_id
):
    category=db.query(Category).filter(Category.id==cat_id).first()
    if category is None :
            raise HTTPException(status_code=404, detail='Category not found.')
    db.query(Category).filter(Category.id==cat_id).delete()
    db.commit()
    
@router.get("/get-categories")
def get_category(db: db_dependency):
    categories = db.query(Category).all()

    if not categories:
        raise HTTPException(
            status_code=404,
            detail="No categories found."
        )

    return categories

