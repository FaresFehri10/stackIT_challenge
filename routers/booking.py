

from datetime import date
from decimal import Decimal
from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Booking, Event, Payment, Ticket
from routers.event import TicketCreate
from routers.user_details import User


router = APIRouter(
    prefix='/booking',
    tags=['User : Ticket Booking']
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

user_test=User(12,"Admin")

class AddTicketToCart(BaseModel):
       ticket_holder: str
       ticket_type: str
       price:Decimal
class BookingCreate(BaseModel):
    user_id: int
    tickets: List[AddTicketToCart]


#select an event and check availibiliy

@router.get("/available")
def get_available_events(db:db_dependency):
    available_events= db.query(Event).filter(Event.status=="SCHEDULED").all()
    if not available_events :
            raise HTTPException(status_code=404, detail="There are currently no scheduled events")
    return available_events

@router.get('/available/{event_id}')
def select_event(db:db_dependency ,event_id:str):
     selected_event=db.query(Event).filter(Event.id==event_id).first()
     if not selected_event  :
            raise HTTPException(status_code=404, detail="There is no event with that exact name")
     
     return selected_event
     


def calculate_amount(db: db_dependency, booking_id: int):

    booking = db.query(Booking).filter(Booking.id == booking_id).first()

    if booking is None:
        return {"message": "Booking not found"}

    amount = sum(ticket.price for ticket in booking.tickets)

    return amount

#select ticket 
@router.get("/{event_id}")
def get_available_tickets(db: db_dependency, event_id: str):

    available=db.query(Event.available).filter(Event.id==event_id).scalar()
    
    event_tickets = (
        db.query(Ticket)
        .filter(
            Ticket.event_id == event_id,
            Ticket.booking_id == None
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
        "empty tickets": event_tickets
    }
from fastapi import HTTPException

@router.post("/book-ticket")
def book_ticket(
    db: db_dependency,
    request_booking: BookingCreate,
    event_id: int
):

    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    if len(request_booking.tickets) == 0:
        raise HTTPException(
            status_code=400,
            detail="No tickets selected"
        )

    if event.available < len(request_booking.tickets):
        raise HTTPException(
            status_code=400,
            detail=f"Only {event.available} tickets available"
        )

    tickets = [
        Ticket(**ticket.model_dump(), event_id=event_id)
        for ticket in request_booking.tickets
    ]

    booking = Booking(
        user_id=request_booking.user_id,
        tickets=tickets
    )

    event.available -= len(tickets)

    try:
        db.add(booking)
        db.commit()
        db.refresh(booking)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Booking failed"
        )

    return booking


class PaymentBaseRequest(BaseModel):
    payment_id: str
    amount: float

# booking payment
@router.post('/payement')
def pay_ticket(
    db: db_dependency,
    payment_request: PaymentBaseRequest,
    booking_id: int
):
    # Check booking exists
    booking = db.query(Booking).filter(Booking.id == booking_id).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    payment_request.amount = calculate_amount(db, booking_id)

    new_payment = Payment(
        **{**payment_request.model_dump(), "booking_id": booking_id}
    )

    try:
        db.add(new_payment)
        db.commit()
        db.refresh(new_payment)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Payment creation failed"
        )
    return new_payment

from fastapi import HTTPException

@router.get('/my-tickets/{booking_id}')
def see_my_tickets(
    db: db_dependency,
    booking_id: int
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking.status != "Accepted":
        raise HTTPException(
            status_code=400,
            detail=f"Tickets are not available. Booking status is {booking.status}"
        )

    return booking.tickets