from flask import Flask, render_template, request, redirect, url_for, flash
import csv
import os
from datetime import datetime, date as date_cls, timedelta

app = Flask(__name__)
app.secret_key = "campusslot-demo-key"

CSV_FILE = "bookings.csv"

# Every bookable room: name, floor, seats and type. Add or remove rooms here
# and the whole site (dropdown, grid, stats) updates automatically.
ROOM_INFO = [
    {"name": "Room 101", "floor": "Ground floor", "seats": 4,  "type": "Study pod"},
    {"name": "Room 102", "floor": "Ground floor", "seats": 6,  "type": "Study room"},
    {"name": "Room 103", "floor": "Ground floor", "seats": 6,  "type": "Study room"},
    {"name": "Room 104", "floor": "Ground floor", "seats": 10, "type": "Discussion room"},
    {"name": "Room 201", "floor": "First floor",  "seats": 4,  "type": "Study pod"},
    {"name": "Room 202", "floor": "First floor",  "seats": 6,  "type": "Study room"},
    {"name": "Room 203", "floor": "First floor",  "seats": 8,  "type": "Discussion room"},
    {"name": "Room 204", "floor": "First floor",  "seats": 12, "type": "Project room"},
    {"name": "Room 301", "floor": "Second floor", "seats": 6,  "type": "Study room"},
    {"name": "Room 302", "floor": "Second floor", "seats": 10, "type": "Discussion room"},
    {"name": "Room 303", "floor": "Second floor", "seats": 15, "type": "Project room"},
    {"name": "Room 304", "floor": "Second floor", "seats": 20, "type": "Seminar hall"},
]
ROOMS = [r["name"] for r in ROOM_INFO]
FIELDS = ["booking_id", "name", "room", "date", "start", "end"]

def read_bookings():
    """Read all saved bookings from the CSV file."""
    if not os.path.exists(CSV_FILE):
        return []

    with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))

def save_bookings(bookings):
    """Save the current bookings back into the CSV file."""
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(bookings)

def has_overlap(room, date, start, end, bookings):
    """Return True if the requested time overlaps an existing booking."""
    for booking in bookings:
        if booking["room"] == room and booking["date"] == date:
            old_start = int(booking["start"])
            old_end = int(booking["end"])

            # Two bookings overlap when each starts before the other ends.
            if start < old_end and end > old_start:
                return True
    return False

def parse_date(text):
    """Return a YYYY-MM-DD string if valid, otherwise None."""
    try:
        return datetime.strptime(text, "%Y-%m-%d").strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        return None

def today_str():
    return date_cls.today().strftime("%Y-%m-%d")

def shift_date(date_text, days):
    d = datetime.strptime(date_text, "%Y-%m-%d").date() + timedelta(days=days)
    return d.strftime("%Y-%m-%d")

@app.route("/")
def index():
    today = today_str()
    selected = parse_date(request.args.get("date")) or today
    if selected < today:
        selected = today
    show_all = request.args.get("view") == "all"

    all_bookings = read_bookings()
    all_bookings.sort(key=lambda b: (b["date"], int(b["start"]), b["room"]))
    day_bookings = [b for b in all_bookings if b["date"] == selected]

    # grid[room] = list of 24 cells; each is None (free) or the booking dict
    grid = {room: [None] * 24 for room in ROOMS}
    for b in day_bookings:
        if b["room"] in grid:
            for hour in range(int(b["start"]), min(int(b["end"]), 24)):
                grid[b["room"]][hour] = b

    rooms_free_now = sum(1 for room in ROOMS if all(c is None for c in grid[room]))
    selected_label = datetime.strptime(selected, "%Y-%m-%d").strftime("%A, %d %B %Y")

    return render_template(
        "index.html",
        room_info=ROOM_INFO,
        rooms=ROOMS,
        grid=grid,
        selected=selected,
        selected_label=selected_label,
        today=today,
        prev_date=shift_date(selected, -1) if selected > today else None,
        next_date=shift_date(selected, 1),
        is_today=(selected == today),
        show_all=show_all,
        bookings=all_bookings if show_all else day_bookings,
        day_count=len(day_bookings),
        total_count=len(all_bookings),
        rooms_free_all_day=rooms_free_now,
    )

@app.route("/book", methods=["POST"])
def book():
    name = request.form.get("name", "").strip()
    room = request.form.get("room", "")
    date = request.form.get("date", "")
    start_text = request.form.get("start", "")
    end_text = request.form.get("end", "")

    back = url_for("index", date=parse_date(date) or today_str())

    if not name or room not in ROOMS or not date or not start_text or not end_text:
        flash("Please complete every field.", "error")
        return redirect(back)

    try:
        datetime.strptime(date, "%Y-%m-%d")
        start = int(start_text)
        end = int(end_text)
    except ValueError:
        flash("Enter a valid date and time.", "error")
        return redirect(url_for("index"))

    if date < today_str():
        flash("You can't book a room in the past. Pick today or a later date.", "error")
        return redirect(url_for("index"))

    if start < 0 or end > 24 or start >= end:
        flash("Choose a valid time range. End time must be after start time.", "error")
        return redirect(back)

    if date == today_str() and end <= datetime.now().hour:
        flash("That time slot has already passed today.", "error")
        return redirect(back)

    bookings = read_bookings()

    if has_overlap(room, date, start, end, bookings):
        flash("That room is already booked during this time. Try another slot or room.", "error")
        return redirect(back)

    next_id = str(max([int(b["booking_id"]) for b in bookings], default=0) + 1)
    bookings.append({
        "booking_id": next_id,
        "name": name,
        "room": room,
        "date": date,
        "start": str(start),
        "end": str(end)
    })
    save_bookings(bookings)

    flash("Your room has been booked successfully!", "success")
    return redirect(back)

@app.route("/cancel/<booking_id>", methods=["POST"])
def cancel(booking_id):
    back = url_for("index", date=parse_date(request.form.get("date")) or today_str(),
                   view="all" if request.form.get("view") == "all" else None)
    bookings = read_bookings()
    updated = [b for b in bookings if b["booking_id"] != booking_id]

    if len(updated) == len(bookings):
        flash("Booking not found.", "error")
    else:
        save_bookings(updated)
        flash("Booking cancelled.", "success")

    return redirect(back)

if __name__ == "__main__":
    app.run(debug=True)
