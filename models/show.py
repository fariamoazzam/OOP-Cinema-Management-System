"""Show class  |  Owner: Noor

A Show links a Movie to a date, time and hall and owns the seats for that show.
Layout: row A = Premium, rows B-C = VIP, remaining rows = Regular.
"""
from models.seat import create_seat

ROWS = "ABCDEF"
SEATS_PER_ROW = 8


class Show:
    def __init__(self, show_id, movie, date, time, hall):
        self.show_id = show_id
        self.movie = movie
        self.date = date
        self.time = time
        self.hall = hall
        self.seats = self._build_seats()   # {"A1": Seat, ...}

    @staticmethod
    def _type_for_row(row):
        if row == "A":
            return "Premium"
        if row in ("B", "C"):
            return "VIP"
        return "Regular"

    def _build_seats(self):
        seats = {}
        for row in ROWS:
            for number in range(1, SEATS_PER_ROW + 1):
                seat = create_seat(self._type_for_row(row), row, number)
                seats[seat.seat_id] = seat
        return seats

    def apply_bookings(self, booked_ids):
        """Mark seats as booked, e.g. from the saved bookings file."""
        for seat_id in booked_ids:
            if seat_id in self.seats and not self.seats[seat_id].is_booked:
                self.seats[seat_id].book()

    def get_price(self, seat_id):
        return self.seats[seat_id].get_price(self.movie.base_price)

    def available_count(self):
        return sum(1 for s in self.seats.values() if not s.is_booked)

    def label(self):
        return f"{self.date} {self.time} - {self.hall}"

    def to_dict(self):
        return {"show_id": self.show_id, "movie_id": self.movie.movie_id,
                "date": self.date, "time": self.time, "hall": self.hall}
