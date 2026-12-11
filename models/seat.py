"""Seat classes  |  Owner: Noor

OOP concepts shown here:
  * Abstraction   - Seat is an abstract base class and cannot be created directly.
  * Inheritance   - RegularSeat, VIPSeat and PremiumSeat inherit from Seat.
  * Polymorphism  - every seat type has its own get_price(), called the same way.
  * Encapsulation - the booked flag is private and changed only through methods.
"""
from abc import ABC, abstractmethod


class Seat(ABC):
    """Base class that holds what every seat has in common."""

    seat_type = "Base"

    def __init__(self, row, number):
        self.row = row
        self.number = number
        self.__booked = False  # private: use book() / release() / is_booked

    @property
    def seat_id(self):
        return f"{self.row}{self.number}"

    @property
    def is_booked(self):
        return self.__booked

    def book(self):
        if self.__booked:
            raise ValueError(f"Seat {self.seat_id} is already booked")
        self.__booked = True

    def release(self):
        self.__booked = False

    @abstractmethod
    def get_price(self, base_price):
        """Each child class must return its own price."""

    def __repr__(self):
        return f"{self.seat_type}Seat({self.seat_id})"


class RegularSeat(Seat):
    seat_type = "Regular"

    def get_price(self, base_price):
        return base_price


class VIPSeat(Seat):
    seat_type = "VIP"

    def get_price(self, base_price):
        return base_price * 1.5


class PremiumSeat(Seat):
    seat_type = "Premium"

    def get_price(self, base_price):
        return base_price * 2


def create_seat(seat_type, row, number):
    """Small factory: build the right seat class from a type name."""
    kinds = {"Regular": RegularSeat, "VIP": VIPSeat, "Premium": PremiumSeat}
    return kinds[seat_type](row, number)
