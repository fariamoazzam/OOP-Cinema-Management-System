"""File handling  |  Owner: Asfa

Reads and writes the JSON data files and the text ticket receipts.
Works safely when a file is missing, empty or damaged.
"""
import json
import os

from models.movie import Movie
from models.show import Show

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MOVIES_FILE = os.path.join(BASE_DIR, "movies.json")
SHOWS_FILE = os.path.join(BASE_DIR, "shows.json")
BOOKINGS_FILE = os.path.join(BASE_DIR, "bookings.json")
TICKETS_DIR = os.path.join(os.path.dirname(BASE_DIR), "tickets")


def load_json(path, default=None):
    """Return the data in a JSON file, or `default` if it is missing/empty/damaged."""
    if default is None:
        default = []
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            return json.loads(content) if content else default
    except FileNotFoundError:
        return default
    except json.JSONDecodeError:
        print(f"Warning: {os.path.basename(path)} is damaged, using empty data.")
        return default


def save_json(path, data):
    """Write to a temporary file first, then replace, so a crash cannot corrupt the data."""
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp_path, path)


def load_movies():
    return [Movie.from_dict(m) for m in load_json(MOVIES_FILE)]


def load_shows():
    """Build Show objects and mark seats that are already booked."""
    movies = {m.movie_id: m for m in load_movies()}
    shows = []
    for s in load_json(SHOWS_FILE):
        movie = movies.get(s["movie_id"])
        if movie is None:
            continue  # skip a show whose movie was removed
        show = Show(s["show_id"], movie, s["date"], s["time"], s["hall"])
        show.apply_bookings(get_booked_seats(show.show_id))
        shows.append(show)
    return shows


def load_bookings():
    return load_json(BOOKINGS_FILE)


def save_booking(record):
    bookings = load_bookings()
    bookings.append(record)
    save_json(BOOKINGS_FILE, bookings)


def get_booked_seats(show_id):
    """All seat ids already booked for one show (read fresh from the file)."""
    taken = set()
    for b in load_bookings():
        if b["show_id"] == show_id:
            taken.update(b["seats"])
    return taken


def make_receipt_text(record):
    line = "=" * 36
    return "\n".join([
        line,
        "      CINEMA TICKET RECEIPT",
        line,
        f"Booking ID : {record['booking_id']}",
        f"Customer   : {record['customer_name']}",
        f"Movie      : {record['movie']}",
        f"Date/Time  : {record['date']} {record['time']}",
        f"Hall       : {record['hall']}",
        f"Seats      : {', '.join(record['seats'])}",
        f"Payment    : {record['payment_method']}",
        f"TOTAL      : Rs. {record['total']:.2f}",
        line,
        "  Enjoy the show!",
        line,
    ])


def write_receipt(record):
    """Save the receipt as tickets/<booking_id>.txt and return its text."""
    os.makedirs(TICKETS_DIR, exist_ok=True)
    text = make_receipt_text(record)
    with open(os.path.join(TICKETS_DIR, f"{record['booking_id']}.txt"), "w", encoding="utf-8") as f:
        f.write(text)
    return text
