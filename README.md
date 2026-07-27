# Event Management API

## Table of Contents

- [Environment Installation](#environment-installation)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
  - [Categories Management](#categories-management)
  - [Event Management](#event-management)
  - [Ticket Management](#ticket-management)
  - [Booking Management](#booking-management)
- [Future Improvements](#future-improvements)
- [Future Features](#future-features)

# Environment Installation

## Create a Python Environment

### Check Python Installation

```bash
python --version
```

### Create a Virtual Environment

Navigate to your project folder:

```bash
cd your_project_folder
```

Create the virtual environment:

```bash
python -m venv venv
```

### Activate the Environment

```bash
venv\Scripts\activate
```

### Install Dependencies Later

```bash
pip install -r requirements.txt
```

---

# Project Structure

```
Project/
│
├── venv/
│   └── Python virtual environment containing the project's installed packages and dependencies.
│
├── routers/
│   ├── booking.py
│   ├── categories_management.py
│   ├── event.py
│   ├── ticket_management.py
│   └── user_details.py
│       └── Contains the API routes/endpoints that handle different features of the application
│          such as bookings, categories, events, tickets, and user information.
│
├── database.py
│   └── Manages the database connection and configuration.
│
├── models.py
│   └── Defines the database models (tables and relationships) used by the application.
│
├── main.py
│   └── The main entry point of the application. It initializes the application and loads the routes.
│
└── alembic/
    └── Handles database migrations, allowing changes to database models to be applied safely.
```

---

# API Documentation

## Categories Management

### Create Category

An admin is able to create a new category.

#### Endpoint

```
POST /categories/add-category
```

#### Body

```json
{
  "category_type": "string",
  "description": "string"
}
```

#### Success Response

```
201 - Successful Response
```

#### Error Response

```
422 - Validation Error
```

#### Example

```json
{
  "category_type": "Festival",
  "description": "Celebratory events featuring entertainment, food, culture, or arts over one or more days."
}
```

---

### Delete Category

An admin is able to delete a category.

#### Endpoint

```
DELETE /categories/del-category/{cat_id}
```

By parsing a category ID, the admin is able to delete a specific category.

#### Response

```
204 - Successful Response
404 - Category is not found
```

#### Example

```
cat_id == 5
```

---

### Get All Categories

An owner is able to get all categories.

#### Endpoint

```
GET /categories/get-categories
```

#### Response

```
200 - Successful Response, all categories will be returned
404 - No category found
```

---

## Event Management

### Create Event

The owner creates one or many events.

#### Endpoint

```
POST /event/create
```

#### Body

```json
{
  "title": "Python Web Workshop",
  "category_id": 2,
  "description": "A hands-on workshop covering FastAPI, SQLAlchemy, and REST API development for beginners and intermediate Python developers.",
  "start_date": "2026-08-15",
  "end_date": "2026-08-15",
  "capacity": 50,
  "available": 50,
  "status": "Upcoming"
}
```

#### Response

```
201 - New event is created
401 - Unauthorized
```

---

### Get All Events

#### Endpoint

```
GET /
```

Return all events.

#### Response

```
200 - Successful Response, all events will be returned
404 - No event found
```

---

### Get Booked Tickets

Count and return how many tickets are booked for a specific event.

#### Endpoint

```
GET /event/booked-ticket/{event_id}
```

#### Response

```
200 - Successful Response, number of booked ticket
404 - No event found
```

---

### Delete Event

Delete an event by parsing event ID.

#### Endpoint

```
DELETE /event/delete-event/{id}
```

#### Response

```
204 - Successful Response
404 - Event is not found
```

---

### Update Event

Update a specific event.

#### Endpoint

```
PATCH /event/{event_id}
```

#### Body

```json
{
  "title": "Advanced FastAPI Workshop",
  "description": "Updated workshop covering advanced FastAPI features, authentication, database integration, and deployment practices.",
  "start_date": "2026-08-20",
  "end_date": "2026-08-21",
  "capacity": 100,
  "status": "NO REGISTRATION"
}
```

#### Response

```
200 OK - Updating is done
204 - Event Not found
```

---

### Get All Bookings

#### Endpoint

```
GET /event/all-booking
```

Owner can render all existing bookings.

#### Response

```
200 - Successful Response, all bookings will be returned
404 - No Booking found
```

---

### Get All Payments

#### Endpoint

```
GET /event/all-payment
```

Owner can render all existing payments.

#### Response

```
200 - Successful Response, all payments will be returned
404 - No Payment found
```

---

### Confirm Payment

Confirm a booking by changing booking and payment status.

#### Endpoint

```
PUT /event/confirm-payment/{booking_id}
```

Owner parses the booking ID.

#### Response

```
200 OK - Confirmation is done
404 - Payment or Booking Not found
400 - Payment rejected
```

---

## Ticket Management

### Create Ticket

Create a new ticket.

#### Endpoint

```
POST /ticket/create-ticket
```

#### Body

```json
{
  "event_id": 3,
  "ticket_holder": "GUEST",
  "ticket_type": "VIP",
  "price": 100
}
```

Ticket types could be:

```
VIP
Standard
Student
Premium
```

#### Response

```
201 - Ticket created
401 - User is not authorized
```

---

### Cancel Ticket

Cancel a ticket by deleting.

#### Endpoint

```
DELETE /ticket/cancel/{ticket_id}
```

An owner is able to delete a ticket by parsing the ticket ID.

#### Response

```
204 - Deleting succeed
404 - Ticket is not found
```

---

### Get Tickets By Event

#### Endpoint

```
GET /ticket/{event_id}
```

Get tickets by event ID.

#### Response

```
200 OK - All tickets belonging to this event will be rendered
404 - Tickets not found
```

---

## Booking Management

### Check Available Tickets

#### Endpoint

```
GET /ticket/{event_id}
```

Check which tickets are available.

#### Response

```
200 OK - All tickets with status "SCHEDULED" will be returned
404 - No event available found
```

---

### Get Available Event

#### Endpoint

```
GET /booking/available/{event_id}
```

Render an available event by parsing the event ID.

#### Response

```
200 OK - Event returned
404 - Event is not found
```

---

### Get Event Tickets

#### Endpoint

```
GET /booking/{event_id}
```

Get tickets related to an event by parsing an event ID.

#### Response

```
200 OK - Tickets are returned
404 - Tickets are not found
```

---

### Create Booking

User is able to create his own booking.

#### Endpoint

```
POST /booking/book-ticket
```

#### Body

```json
{
  "user_id": 0,
  "tickets": [
    {
      "ticket_holder": "string",
      "ticket_type": "string",
      "price": 0
    }
  ]
}
```

#### Response

```
200 OK - Booking is done
400 - No tickets selected
404 - You're selected more than available tickets
500 - Booking failed
```

---

### Payment

Finish your payment by parsing the booking ID.

#### Endpoint

```
POST /booking/payement
```

#### Body

```json
{
  "payment_id": "string",
  "amount": 0
}
```

#### Response

```
200 OK - Payment done
404 - No Booking is found
500 - Payment failed
```

---

### Get User Booking

Parse the ID to check the booking.

#### Endpoint

```
GET /booking/booking/{user_id}
```

#### Response

```
200 OK - Render booking
404 - No booking found
400 - Ticket are not available now
```

---

# Future Improvements

Although the current API provides the main event management workflow, several improvements can make the system more realistic, secure, and scalable.

## Improve Data Handling

The current implementation can be improved by introducing more detailed data validation and management.

---

## Ticket Stock Management

Currently, users can select any ticket type:

```
VIP
Standard
Student
Premium
```

without checking the real availability of each ticket category.

Possible improvements:

- Add ticket inventory management.
- Track the quantity available for each ticket type.
- Prevent users from booking unavailable tickets.
- Automatically decrease ticket quantity after successful booking.
- Restore ticket availability after booking cancellation.

Example:

```text
VIP Tickets:
Total: 100
Available: 20
Booked: 80
```

---

## Backend Price Management

Currently, users provide the ticket price manually during booking.

This should be managed by the backend to prevent incorrect pricing.

Possible improvements:

- Store ticket prices in the database.
- Retrieve ticket prices automatically based on:
  - Event ID.
  - Ticket type.
  - User category.
- Calculate the total booking amount in the backend.
- Prevent users from modifying ticket prices.

Example:

```text
VIP Ticket      -> 100€
Standard Ticket -> 50€
Student Ticket  -> 30€
Premium Ticket  -> 150€
```

---

# Future Features

The following services can be implemented to improve the architecture and functionality of the application.

---

## User Management Service

A dedicated user management system can be added.

Possible features:

- User registration.
- User authentication.
- Role management:
  - Admin.
  - Owner.
  - User.
- Profile management.
- User booking history.
- Permission control for protected endpoints.

---

## Payment Service

A separate payment service can be introduced to handle financial operations.

Possible features:

- Payment processing.
- Payment verification.
- Payment status tracking.
- Integration with external payment providers.
- Payment history management.
- Refund handling.

---

## Stock Management Service

A stock management service can improve ticket availability handling.

Possible features:

- Real-time ticket availability tracking.
- Automatic stock updates after booking.
- Ticket reservation before payment confirmation.
- Stock restoration after cancellation.
- Notifications when ticket availability becomes low.

---
