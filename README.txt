CAMPUSSLOT - RUN GUIDE

1. Extract the CampusSlot ZIP folder.
2. Open the folder in VS Code.
3. Open the VS Code terminal in this folder.
4. Run: py -m pip install -r requirements.txt
5. Run: py app.py
6. Open http://127.0.0.1:5000 in your browser.

Features:
- Date selector (previous/next day, today shortcut) shows which rooms are free or booked, hour by hour.
- 12 rooms. To add or remove rooms, edit ROOM_INFO at the top of app.py.
- Click any free slot in the grid to prefill the booking form.
- Past dates and past hours are blocked.

Bookings are saved in bookings.csv. Keep this file to preserve reservations.

Overlap rule:
For the same room and date, a new booking is rejected when:
new_start < existing_end AND new_end > existing_start

Example: existing 10:00-12:00; new 11:00-13:00 is rejected.
New 12:00-14:00 is allowed (back-to-back bookings are okay).

This is a student project prototype, not a production booking platform.
