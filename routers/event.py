from datetime import date
from decimal import Decimal
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException ,status
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy import select
from sqlalchemy.orm import Session
from routers.tickets_management import TicketCreate
from database import SessionLocal
from models import Booking, Category, Event, Payment, Ticket
from routers.user_details import User

router = APIRouter(
    prefix='/event',
    tags=['Admin : Event Managment']
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]


user_test=User(12,"Admin")


""" 

 Event Managment 

"""

#How a request Body look like to create new Event
class EventCreate(BaseModel):
    title:str =Field(min_length=4,max_length=30)
    category_id:int = Field(gt=0)
    description:str=Field(min_length=10)
    start_date:date
    end_date:date
    capacity:int=Field(gt=0)
    available:int=Field(default=capacity)
    status:str=Field(min_length=4)
    @field_validator("start_date")
    @classmethod
    def validate_start_date(cls, value):
        if value < date.today():
            raise ValueError(
                "start_date cannot be in the past"
            )
        return value
    @model_validator(mode="after")
    def validate_date_order(self):
        if self.end_date < self.start_date:
            raise ValueError(
                "end_date must be after start_date"
            )
        return self
#request Body for Event update
class EventUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    start_date: date | None = None
    end_date:date | None =None
    capacity: int | None =Field(None , gt=0)
    status : str |None =None
    @field_validator("start_date")
    @classmethod
    def validate_start_date(cls, value):
            if value is not None and value < date.today():
                raise ValueError(
                    "start_date cannot be in the past"
                )
            return value
    
    
    @model_validator(mode="after")
    def validate_date_order(self):
            if self.end_date is not None and self.end_date < self.start_date:
                raise ValueError(
                    "end_date must be after start_date"
                )
            return self

#create an event
@router.post("/create",status_code=status.HTTP_201_CREATED)
def create_event(db:db_dependency,event_request:EventCreate):
    if user_test.get_role()=="Admin":
        new_event=Event(**event_request.model_dump())
        db.add(new_event)
        db.commit()
    else :
        raise HTTPException(
           status_code=status.HTTP_401_UNAUTHORIZED,
           detail="User authentication required"
        )


# Return all events
@router.get("/")
def get_events(db: db_dependency):
    events = db.query(Event).all()

    if not events:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No events found."
        )

    return events

@router.get("/booked-ticket/{event_id}")
def get_booked_tickets(db: db_dependency, event_id: int):
    event = db.query(Event).filter(Event.id == event_id).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found."
        )

    count = (
        db.query(Ticket)
        .filter(
            Ticket.event_id == event_id,
            Ticket.booking_id.isnot(None)
        )
        .count()
    )

    return count


#Delete an event by  id
@router.delete("/delete-event/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_event(db:db_dependency,id:int):
    event=db.query(Event).filter(Event.id==id).first()
    if event is None :
        raise HTTPException(status_code=404, detail='Event not found.')
    db.query(Event).filter(Event.id==id).delete()
    db.commit()


#update event informations
@router.patch('/{event_id}',status_code=status.HTTP_200_OK)
def update_event(db:db_dependency,new_update:EventUpdate,event_id):
     event=db.query(Event).filter(Event.id==event_id).first()
     if event is None :
            raise HTTPException(status_code=404, detail='Event not found.')
     for key, value in new_update.model_dump(exclude_unset=True).items():
        setattr(event, key, value)
     
     db.commit()
     db.refresh(event)
     return event


@router.get("/all-booking")
def get_booking(db:db_dependency):
    return db.query(Booking)\
        .all()

@router.get("/all-payment")
def get_payments(db:db_dependency):
    return db.query(Payment)\
        .all()

@router.put("/confirm-payment/{booking_id}",status_code=status.HTTP_200_OK)
def confirm_payment(db: db_dependency,confirm:bool,booking_id: int):

    booking = db.query(Booking).filter(Booking.id == booking_id).first()

    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if confirm :

        booking.status = "Accepted"

        payment = db.query(Payment).filter(Payment.booking_id == booking_id).first()

        if not payment:
            raise HTTPException(status_code=404, detail="Payment not found")

        payment.status = "Confirmed"

        db.commit()
        db.refresh(booking)
        db.refresh(payment)
    else :
        raise HTTPException(status_code=400, detail="Payment rejected")

    return {
        "message": "Payment confirmed successfully",
        "booking_status": booking.status,
        "payment_status": payment.status,
    }