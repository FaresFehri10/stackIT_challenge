
from decimal import Decimal
from typing import Annotated

from alembic.util import status
from fastapi import APIRouter, Depends, HTTPException,status
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Event, Ticket
from routers.user_details import User


router = APIRouter(
    prefix='/ticket',
    tags=['Admin : Ticket management']
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]


""" 

Tickets Managment 

"""
user_test=User(12,"Admin")

class TicketCreate(BaseModel): 
    event_id: int
    ticket_holder:str
    ticket_type: str
    price: Decimal
    model_config = ConfigDict(from_attributes=True)
class TicketUpdate(BaseModel):
    status:str|None

@router.post("/create-ticket", status_code=status.HTTP_201_CREATED)
def create_ticket(db:db_dependency,ticket_request:TicketCreate):
     if user_test.get_role()=="Admin":
             new_ticket=Ticket(**ticket_request.model_dump())
             db.add(new_ticket)
             db.commit()
     else :
        raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User authentication required"
             )

@router.delete("/cancel/{ticket_id}",status_code=status.HTTP_204_NO_CONTENT)
def cancel_ticket(db:db_dependency,ticket_id):
     all_tickets= db.query(Ticket).filter(Ticket.id==ticket_id).first()
     if all_tickets is None :
                raise HTTPException(status_code=404, detail='Ticket is not found.')
     db.query(Ticket).filter(Ticket.id==ticket_id).delete()
     db.commit()

#select ticket 
@router.get("/{event_id}")
def get_available_tickets(db: db_dependency, event_id: str):

    available=db.query(Event.available).filter(Event.id==event_id).scalar()

    event_tickets = (
        db.query(Ticket)
        .filter(
            Ticket.event_id == event_id,
            Ticket.booking_id != None
        )
        .all()
    )

    if available<0:
        raise HTTPException(
            status_code=404,
            detail="There are no available tickets for this event"
        )
   
    return {
        "message": f"There are {available} tickets available",
        "tickets": event_tickets
    }