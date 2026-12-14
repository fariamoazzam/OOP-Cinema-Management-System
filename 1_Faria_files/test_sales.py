"""Run from project root:  python faria/test_sales.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from faria.sales_report import SalesReport

empty = SalesReport([])
assert empty.total_revenue() == 0 and empty.tickets_sold() == 0
assert empty.most_popular_movie() is None

data = [
    {"movie": "A", "seats": ["A1", "B1"], "total": 2800},
    {"movie": "A", "seats": ["F1"], "total": 800},
    {"movie": "B", "seats": ["C2"], "total": 1200},
]
r = SalesReport(data)
assert r.booking_count() == 3
assert r.total_revenue() == 4800
assert r.tickets_sold() == 4
assert r.most_popular_movie() == ("A", 3)
assert r.revenue_by_movie() == {"A": 3600, "B": 1200}
assert r.tickets_by_seat_type() == {"Regular": 1, "VIP": 2, "Premium": 1}
print("Faria tests passed")
