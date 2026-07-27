from sqlalchemy.orm import relationship

from database import Base
from sqlalchemy import Column, DateTime, Float, Integer, Numeric, String, Boolean, ForeignKey,Date, func


class Event(Base):
    __tablename__="event"

    id=Column(Integer,primary_key=True,index=True) 
    title=Column(String,nullable=False)
    category_id=Column(Integer,ForeignKey("category.id"))
    description=Column(String)
    start_date=Column(Date,nullable=False)
    end_date=Column(Date,nullable=False)
    capacity=Column(Integer,nullable=False)
    available=Column(Integer,default=0,nullable=False)
    status=Column(String,nullable=False)
    tickets=relationship("Ticket", back_populates="event",cascade="all, delete")
    category=(relationship("Category", back_populates="events"))
    

class Ticket(Base) :
    __tablename__="ticket"
    id=Column(Integer,primary_key=True,index=True)
    ticket_holder=Column(String)
    event_id = Column(Integer, ForeignKey("event.id"),nullable=False)
    booking_id = Column(Integer, ForeignKey("booking.id"))
    ticket_type=Column(String)
    price=Column(Numeric(10,2))
    event =relationship("Event", back_populates="tickets")
    booking=(relationship("Booking", back_populates="tickets"))


class Category(Base) :
    __tablename__="category"
    id=Column(Integer,primary_key=True)
    category_type=Column(String,nullable=False)
    description=Column(String)
    events=(relationship("Event", back_populates="category"))

class Booking(Base):
    __tablename__ = "booking"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, nullable=False)


    status = Column(
        String(20),
        default="PENDING"
    )  

    booking_date = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    payment=(relationship("Payment", back_populates="booking",uselist=False))
    tickets=(relationship("Ticket", back_populates="booking",cascade="all, delete"))



 
    
class Payment(Base):
    __tablename__ = "payment"

    id = Column(Integer, primary_key=True, index=True)

    booking_id = Column(
        Integer,
        ForeignKey("booking.id"),
        nullable=False
    )
    booking=(relationship("Booking", back_populates="payment",uselist=False))

    payment_id = Column(
        String(100),
        unique=True,
        nullable=False
    )

    amount = Column(
        Float,
        nullable=False
    )


    status = Column(
        String(20),
        default="PENDING"
    )  

    





