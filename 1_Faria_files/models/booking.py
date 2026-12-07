"""Booking class  |  Owner: Team Leader (hardest feature)

Connects a customer, a show and the chosen seats, calculates the total and
PREVENTS DOUBLE BOOKING by re-checking the saved file right before saving.
"""
import threading
import uuid
from datetime import datetime

from data import file_manager

# Makes "check seats + save" one step, so two users cannot sneak in between.
_booking_lock = threading.Lock()


class SeatAlreadyBookedError(Exception):
    """Raised when a chosen seat was taken by someone else."""


class Booking:
    def __init__(self, customer, show, seat_ids, payment_method="Cash"):
        self.booking_id = "BK" + uuid.uuid4().hex[:6].upper()
        self.customer = customer
        self.show = show
        self.seat_ids = sorted(seat_ids)
        self.__payment_method = payment_method   # private (encapsulation)

    def get_payment_summary(self):
        return self.__payment_method

    def calculate_total(self):
        # Polymorphism: same get_price() call, different result per seat type
        return sum(self.show.get_price(s) for s in self.seat_ids)

    def validate(self):
        if not self.customer.is_valid():
            raise ValueError("Please enter the customer name and contact.")
        if not self.seat_ids:
            raise ValueError("Please select at least one seat.")
        unknown = [s for s in self.seat_ids if s not in self.show.seats]
        if unknown:
            raise ValueError(f"Unknown seat(s): {', '.join(unknown)}")

    def to_record(self):
        return {
            "booking_id": self.booking_id,
            "customer_name": self.customer.name,
            "contact": self.customer.contact,
            "show_id": self.show.show_id,
            "movie": self.show.movie.title,
            "date": self.show.date,
            "time": self.show.time,
            "hall": self.show.hall,
            "seats": self.seat_ids,
            "total": self.calculate_total(),
            "payment_method": self.__payment_method,
            "booked_at": datetime.now().isoformat(timespec="seconds"),
        }

    def confirm(self):
        """Validate, re-check the file, save the booking and write the receipt.

        Returns (record, receipt_text). Raises SeatAlreadyBookedError if a seat is taken.
        """
        self.validate()
        with _booking_lock:
            taken = file_manager.get_booked_seats(self.show.show_id)
            clash = [s for s in self.seat_ids if s in taken]
            if clash:
                self.show.apply_bookings(taken)   # refresh the seat map
                raise SeatAlreadyBookedError(
                    f"Seat(s) already booked: {', '.join(clash)}")
            record = self.to_record()
            file_manager.save_booking(record)
        for s in self.seat_ids:
            if not self.show.seats[s].is_booked:
                self.show.seats[s].book()
        return record, file_manager.write_receipt(record)
