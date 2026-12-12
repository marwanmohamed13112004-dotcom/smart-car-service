# 🚗 Smart Car Service

A desktop application for managing a car maintenance workshop, built with **Python**, **OOP** and **Tkinter**.

> Built as a final project after completing the *Python OOP & GUI* course at **Instance Academy**.

## Features

| Role | What they can do |
|------|------------------|
| **Admin** | Add / remove employees, manage the list of services |
| **Receptionist** | Register customers and cars, create maintenance orders, assign mechanics, add services to orders, create invoices, receive cash payments |
| **Mechanic** | View only their assigned orders, update order status, add repair notes |

### Business rules
- No duplicate usernames, customer phone numbers, or plate numbers
- One car per customer
- A service that is used in an order cannot be deleted
- Order status flow: `Pending → In Progress → Completed` (or `Cancelled`)
- An invoice can only be created for a completed order that has a mechanic and at least one service

## OOP concepts used
- **Inheritance:** `Admin`, `Receptionist` and `Mechanic` inherit from `User`
- **Encapsulation:** validation lives inside the classes
- **Composition:** `Car → Customer`, `MaintenanceOrder → Car / Mechanic / Services`, `Invoice → Order`

## Run it

Requires Python 3.8+ (Tkinter comes with Python).

```bash
python smart_car_service.py
```

### Demo accounts

| Role | Username | Password |
|------|----------|----------|
| Admin | `ahmed` | `1234` |
| Receptionist | `sara` | `5678` |
| Mechanic | `mohamed` | `9999` |

## Limitations / next steps
- Data is stored in memory only (it resets when the app closes) → add SQLite
- Passwords are stored as plain text → add hashing
- Split the code into separate modules (models / GUI)

## Screenshots
_Add screenshots here._
