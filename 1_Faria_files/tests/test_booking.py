"""Quick checks. Run from the project root:  python tests/test_booking.py"""
import os, sys, tempfile, shutil
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data import file_manager as fm
from models import Customer
from models.booking import Booking, SeatAlreadyBookedError

# Use temporary files so real data is not touched
tmp = tempfile.mkdtemp()
fm.BOOKINGS_FILE = os.path.join(tmp, "bookings.json")
fm.TICKETS_DIR = os.path.join(tmp, "tickets")

show = fm.load_shows()[0]            # base price 800
me = Customer("Test User", "0300-0000000")

# 1. prices: Regular x1, VIP x1.5, Premium x2
assert show.get_price("F1") == 800 and show.get_price("B1") == 1200 and show.get_price("A1") == 1600
# 2. total = sum of seat prices
b1 = Booking(me, show, ["A1", "B1", "F1"], "Card")
assert b1.calculate_total() == 3600
# 3. booking saves and writes a receipt
record, receipt = b1.confirm()
assert record["booking_id"] in receipt and os.path.exists(os.path.join(fm.TICKETS_DIR, record["booking_id"] + ".txt"))
# 4. double booking is blocked (even from a fresh Show object, as after a restart)
fresh = fm.load_shows()[0]
assert fresh.seats["A1"].is_booked
try:
    Booking(me, fresh, ["A1"]).confirm(); raise SystemExit("FAIL: double booking allowed")
except SeatAlreadyBookedError:
    pass
# 5. no seats / empty customer rejected
for bad in (Booking(me, fresh, []), Booking(Customer("", ""), fresh, ["C5"])):
    try:
        bad.confirm(); raise SystemExit("FAIL: bad booking accepted")
    except ValueError:
        pass
# 6. missing / empty files do not crash
os.remove(fm.BOOKINGS_FILE)
assert fm.load_bookings() == []
open(fm.BOOKINGS_FILE, "w").close()
assert fm.load_bookings() == []

shutil.rmtree(tmp)
print("All tests passed")
