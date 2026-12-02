# CampusSlot

**A simple campus room-booking prototype for university and college study spaces.**

CampusSlot helps students check room availability for a selected date, reserve a room for a time interval, and cancel an existing booking. It checks for overlapping reservations so the same room cannot be booked for conflicting times.

## Features

- **12 configurable rooms** across three floors, with room types and seating capacities.
- **Date-based availability** with previous-day, next-day, and Today navigation.
- **24-hour availability grid** showing each room's free and booked hourly slots.
- **Quick booking form** for a student's name, room, date, start hour, and end hour.
- **Overlap prevention** for bookings made for the same room and date.
- **Alternative room visibility** through the availability grid, so users can check other rooms when a preferred room is occupied.
- **Booking cancellation** from the schedule.
- **CSV storage** using `bookings.csv`.

## How the overlap check works

A new booking is rejected when it overlaps an existing booking for the **same room on the same date**.

The condition used in the application is:

```text
new_start < existing_end AND new_end > existing_start
```

For example, if Room 101 is booked from 10:00 to 12:00:

| New request | Result |
|---|---|
| 11:00–13:00 | Rejected — overlaps |
| 09:00–11:00 | Rejected — overlaps |
| 12:00–14:00 | Allowed — starts when the earlier booking ends |

Back-to-back bookings are allowed.

## Technology

- **Python** — application logic
- **Flask** — web framework
- **HTML** — page structure and booking interface
- **CSS** — styling
- **CSV** — local booking data storage

## Project files

| File | Purpose |
|---|---|
| `app.py` | Flask application, room data, booking validation, and cancellation |
| `index.html` | Main page and booking interface |
| `style.css` | Page styling |
| `bookings.csv` | Stores saved bookings |
| `requirements.txt` | Python dependency list |
| `README.txt` | Original quick-start notes |

## Setup and run

### 1. Install Python

Make sure Python is installed on your computer.

### 2. Arrange the Flask template and static folders

Flask looks for HTML templates in a folder named `templates` and static files (such as CSS) in a folder named `static`. Before running the project, arrange the files like this:

```text
CampusSlot/
├── app.py
├── bookings.csv
├── requirements.txt
├── templates/
│   └── index.html
└── static/
    └── style.css
```

Move `index.html` into the `templates` folder and `style.css` into the `static` folder. Keep `app.py`, `bookings.csv`, and `requirements.txt` in the main project folder.

### 3. Install the dependency

Open a terminal in the main project folder and run:

```bash
py -m pip install -r requirements.txt
```

### 4. Start the application

```bash
py app.py
```

### 5. Open the website

Visit:

```text
http://127.0.0.1:5000
```

## Room configuration

The room list is defined in `ROOM_INFO` near the top of `app.py`. Each room has a name, floor, seating capacity, and room type. You can edit this list to add, remove, or change rooms.

## Current limitations

- This is a **student project prototype**, not a production-ready booking service.
- Bookings are stored in a local CSV file; the file must be retained to preserve booking records.
- Time slots use whole-hour intervals rather than minutes.
- The current prototype does not include student accounts, sign-in, or role-based access.
- The app is intended for local demonstration; production deployment would need additional security and data-management work.

## Project status

Built as an educational project to demonstrate a basic Flask web application, form handling, date and time validation, CSV file operations, and booking-conflict logic.
