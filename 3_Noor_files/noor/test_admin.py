"""Run from project root:  python noor/test_admin.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from noor.admin_auth import Admin, DEFAULT_ADMIN
from noor.bookings_view import search_bookings

assert DEFAULT_ADMIN.check_login("admin", "admin123")
assert not DEFAULT_ADMIN.check_login("admin", "wrong")
assert not DEFAULT_ADMIN.check_login("someone", "admin123")
assert Admin.hash_password("a") != "a"

data = [
    {"booking_id": "BK1", "customer_name": "Sara", "contact": "0300", "movie": "X", "booked_at": "2026-01-01T10:00:00"},
    {"booking_id": "BK2", "customer_name": "Ali", "contact": "0311", "movie": "Y", "booked_at": "2026-01-02T10:00:00"},
]
assert len(search_bookings(data)) == 2
assert search_bookings(data)[0]["booking_id"] == "BK2"          # newest first
assert [b["booking_id"] for b in search_bookings(data, "sar")] == ["BK1"]
assert [b["booking_id"] for b in search_bookings(data, movie="Y")] == ["BK2"]
assert search_bookings(data, "zzz") == []
print("Noor tests passed")
