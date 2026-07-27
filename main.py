from fastapi import FastAPI, Request, status
from models import Base
from database import engine
from routers import *
from fastapi.responses import RedirectResponse

from routers import booking
from routers import categories_management
from routers import event
from routers import tickets_management

app=FastAPI()


Base.metadata.create_all(bind=engine)

app.include_router(tickets_management.router)

app.include_router(booking.router)
app.include_router(categories_management.router)
app.include_router(event.router)
